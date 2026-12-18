"""Core agent loop implementation."""

from dataclasses import dataclass
from typing import Any

from . import ui
from .context import ProjectContext, build_system_prompt
from .conversation import ConversationHistory
from .llm import DeepSeekClient, ToolCall
from .permissions import PermissionLevel, PermissionManager, PermissionRequest
from .tools.base import ToolRegistry, create_default_registry

MAX_TOOL_RESULT_CHARS = 16000


def _cap_result(result: str, limit: int = MAX_TOOL_RESULT_CHARS) -> str:
    """Keep the start and end of an oversized tool result."""
    if len(result) <= limit:
        return result
    half = limit // 2
    return result[:half] + f"\n... ({len(result) - limit} chars omitted) ...\n" + result[-half:]


@dataclass
class AgentConfig:
    """Configuration for the agent."""

    max_turns: int = 50
    trust_mode: bool = False
    yolo_mode: bool = (
        False  # Skip all permission prompts (like Claude Code's --dangerously-skip-permissions)
    )
    verbose: bool = False


def _empty_usage() -> dict[str, int]:
    return {"prompt_tokens": 0, "cached_tokens": 0, "completion_tokens": 0, "requests": 0}


class Agent:
    """Main agent that orchestrates the LLM and tools."""

    def __init__(
        self,
        client: DeepSeekClient,
        context: ProjectContext,
        config: AgentConfig | None = None,
        registry: ToolRegistry | None = None,
    ):
        self.client = client
        self.context = context
        self.config = config or AgentConfig()
        self.registry = registry or create_default_registry()
        self.permissions = PermissionManager(
            trust_mode=self.config.trust_mode,
            yolo_mode=self.config.yolo_mode,
        )

        # Build system prompt
        self.system_prompt = build_system_prompt(context)

        # Initialize conversation
        self.history = ConversationHistory(system_prompt=self.system_prompt)

        # Token usage: for the current request, and for the whole session
        self.task_usage = _empty_usage()
        self.session_usage = _empty_usage()

    def _add_usage(self, usage: dict[str, int]) -> None:
        for key in self.task_usage:
            self.task_usage[key] += usage.get(key, 0)
            self.session_usage[key] += usage.get(key, 0)

    def _finish_task(self) -> None:
        ui.print_usage(self.task_usage, self.session_usage)
        self.task_usage = _empty_usage()

    def _get_permission(self, request: PermissionRequest) -> bool:
        """
        Check permission for a tool call, prompting user if needed.

        Returns True if allowed, False if denied.
        """
        if request.level == PermissionLevel.AUTO:
            return True

        if request.level == PermissionLevel.DENY:
            if request.reason:
                ui.print_error(f"Blocked: {request.reason}")
            else:
                ui.print_error("This operation is blocked for safety.")
            return False

        # ASK level - prompt user
        prompt = self.permissions.format_permission_prompt(request)
        choice = ui.ask_permission(prompt)

        if choice == "y":
            return True
        elif choice == "always":
            # Add to session allowlist
            tool_name = request.tool_name
            if tool_name == "bash":
                cmd = request.tool_input.get("command", "")
                # Extract command prefix for allowlist
                cmd_prefix = cmd.split()[0] if cmd else ""
                if cmd_prefix:
                    self.permissions.add_to_allowlist(f"bash({cmd_prefix}*)")
                    ui.print_info(f"Added 'bash({cmd_prefix}*)' to session allowlist")
            elif tool_name in ("write_file", "edit_file"):
                path = request.tool_input.get("path", "")
                self.permissions.add_to_allowlist(f"write({path})")
                ui.print_info(f"Added 'write({path})' to session allowlist")
            return True
        else:
            return False

    def _execute_tool(self, tool_call: ToolCall) -> str:
        """Execute a single tool call and return the result."""
        tool = self.registry.get(tool_call.name)

        if not tool:
            return f"Error: Unknown tool '{tool_call.name}'"

        # Check permissions
        perm_request = self.permissions.check_permission(tool_call.name, tool_call.arguments)

        if not self._get_permission(perm_request):
            return "Permission denied by user."

        # Execute the tool
        try:
            result = tool.execute(**tool_call.arguments)
            return _cap_result(str(result))
        except Exception as e:
            return f"Error executing tool: {e}"

    def _process_tool_calls(self, tool_calls: list[ToolCall]) -> list[dict[str, Any]]:
        """Process all tool calls and return results."""
        results = []

        for tc in tool_calls:
            # Show tool call
            ui.print_tool_call(tc.name, tc.arguments)

            # Execute
            result = self._execute_tool(tc)

            # Show result (truncated)
            success = not result.startswith("Error")
            ui.print_tool_result(result, success=success)

            # Format for API
            results.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": result,
                }
            )

        return results

    def run_turn(self, user_message: str | None = None) -> str | None:
        """
        Run a single agent turn with streaming support.

        Args:
            user_message: Optional user message to add before the turn

        Returns:
            Final text response from assistant, or None if still processing
        """
        # Add user message if provided
        if user_message:
            self.history.add_user_message(user_message)

        # Get tool schemas
        tool_schemas = self.registry.get_schemas()

        # Build messages for API
        messages = self.history.get_full_context()

        # Track if we've started streaming content
        streaming_started = False

        def on_content_chunk(chunk: str) -> None:
            """Called for each streamed content chunk."""
            nonlocal streaming_started
            if not streaming_started:
                streaming_started = True
            ui.print_stream_chunk(chunk)

        # Call LLM with streaming
        with ui.print_thinking():
            response = self.client.chat_stream(
                messages,
                tools=tool_schemas,
                on_content=on_content_chunk,
            )

        # End the streaming line if we streamed content
        if streaming_started:
            ui.end_stream()

        if response.usage:
            self._add_usage(response.usage)

        # Add assistant message to history
        assistant_msg = self.client.format_assistant_message(response)
        self.history.add_assistant_message(assistant_msg)

        # Check if done (no tool calls)
        if not response.has_tool_calls:
            # Content was already streamed, just return it
            return response.content

        # Process tool calls
        tool_results = self._process_tool_calls(response.tool_calls)
        self.history.add_tool_results(tool_results)

        # Continue processing (tool results added, ready for next turn)
        return None

    def run(self, task: str) -> str:
        """
        Run the agent loop until task is complete.

        Args:
            task: The task/prompt to execute

        Returns:
            Final response from the agent
        """
        # Add initial task
        self.history.add_user_message(task)

        for turn in range(self.config.max_turns):
            # Run a turn (don't add message, already added)
            result = self.run_turn(user_message=None)

            if result is not None:
                # Agent is done
                self._finish_task()
                return result

        # Max turns reached
        self._finish_task()
        ui.print_warning(f"Reached maximum turns ({self.config.max_turns})")
        return "Task incomplete - maximum turns reached."

    def chat(self, message: str) -> str:
        """
        Send a chat message and get response (for interactive mode).

        This runs the full agent loop for a single user message.
        """
        for turn in range(self.config.max_turns):
            if turn == 0:
                result = self.run_turn(user_message=message)
            else:
                result = self.run_turn(user_message=None)

            if result is not None:
                self._finish_task()
                return result

        self._finish_task()
        ui.print_warning(f"Reached maximum turns ({self.config.max_turns})")
        return "Response incomplete - maximum turns reached."

    def reset(self) -> None:
        """Reset conversation history."""
        self.history = ConversationHistory(system_prompt=self.system_prompt)


def create_agent(
    api_key: str | None = None,
    model: str | None = None,
    working_dir: str = ".",
    trust_mode: bool = False,
    yolo_mode: bool = False,
    max_turns: int = 50,
) -> Agent:
    """
    Create an agent with default configuration.

    Args:
        api_key: DeepSeek API key (or use DEEPSEEK_API_KEY env var)
        model: Model to use (default: deepseek-chat)
        working_dir: Working directory
        trust_mode: Auto-approve safe operations
        yolo_mode: Skip ALL permission prompts (dangerous!)
        max_turns: Maximum turns per task

    Returns:
        Configured Agent instance
    """
    from .context import get_project_context

    client = DeepSeekClient(api_key=api_key, model=model)
    context = get_project_context(working_dir)
    config = AgentConfig(max_turns=max_turns, trust_mode=trust_mode, yolo_mode=yolo_mode)

    return Agent(client=client, context=context, config=config)
