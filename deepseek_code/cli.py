"""CLI entry point for DeepSeek Code."""

import os
import sys
from typing import Optional

import openai
import typer
from dotenv import load_dotenv
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.key_binding import KeyBindings
from rich.console import Console

from . import __version__, ui
from .agent import Agent, AgentConfig
from .config import get_api_key, remove_api_key, set_api_key
from .context import get_project_context
from .llm import DeepSeekClient

# Load environment variables from .env file
load_dotenv()

app = typer.Typer(
    name="deepseek-code",
    help="AI coding assistant powered by DeepSeek-V3",
    add_completion=False,
)

console = Console()


def explain_api_error(err: Exception, base_url: str) -> str:
    """Turn an API exception into one line a person can act on."""
    host = base_url.split("://", 1)[-1].split("/", 1)[0]
    if isinstance(err, openai.APIConnectionError):
        return (
            f"Can't reach {host}. Check your internet connection, VPN or DNS, "
            "or the DEEPSEEK_BASE_URL setting."
        )
    if isinstance(err, openai.AuthenticationError):
        return "DeepSeek rejected the API key. Run `deepseek-code login` to set a new one."
    if isinstance(err, openai.RateLimitError):
        return "DeepSeek is rate-limiting requests, or the account is out of balance."
    if isinstance(err, openai.NotFoundError):
        return "The model or endpoint wasn't found. Try `--model deepseek-flash`."
    return f"DeepSeek API error: {err}"


def get_prompt_session() -> PromptSession:
    """Create a prompt session with history and multiline support."""
    history_dir = os.path.expanduser("~/.deepseek-code")
    os.makedirs(history_dir, exist_ok=True)
    history_file = os.path.join(history_dir, "prompt_history")

    bindings = KeyBindings()

    @bindings.add("enter")
    def _(event):
        event.current_buffer.validate_and_handle()

    @bindings.add("c-j")
    def _(event):
        event.current_buffer.insert_text("\n")

    return PromptSession(
        history=FileHistory(history_file),
        key_bindings=bindings,
        multiline=True,
    )


def interactive_loop(agent: Agent) -> None:
    """Run the interactive REPL loop."""
    session = get_prompt_session()

    while True:
        try:
            # Get user input
            user_input = session.prompt("\n> ").strip()

            if not user_input:
                continue

            # Handle special commands
            if user_input.lower() in ("quit", "exit", "q"):
                ui.print_goodbye()
                break

            if user_input.lower() == "clear":
                agent.reset()
                console.print("[info]Conversation cleared.[/info]")
                continue

            if user_input.lower() == "help":
                print_help(agent)
                continue

            # Toggle YOLO mode
            if user_input.lower() in ("/yolo", "yolo"):
                agent.permissions.yolo_mode = not agent.permissions.yolo_mode
                agent.config.yolo_mode = agent.permissions.yolo_mode
                if agent.permissions.yolo_mode:
                    console.print("[bold red]⚠️  YOLO MODE ENABLED ⚠️[/bold red]")
                    console.print("[yellow]All permission prompts will be skipped![/yellow]")
                else:
                    console.print("[green]YOLO mode disabled.[/green]")
                    console.print("[dim]Permission prompts are now active.[/dim]")
                continue

            # Toggle trust mode
            if user_input.lower() in ("/trust", "trust"):
                agent.permissions.trust_mode = not agent.permissions.trust_mode
                agent.config.trust_mode = agent.permissions.trust_mode
                if agent.permissions.trust_mode:
                    console.print("[cyan]Trust mode enabled.[/cyan]")
                else:
                    console.print("[dim]Trust mode disabled.[/dim]")
                continue

            # Show current mode status
            if user_input.lower() in ("/status", "status"):
                print_status(agent)
                continue

            # Process the message
            agent.chat(user_input)

        except openai.APIError as err:
            console.print(f"[red]{explain_api_error(err, agent.client.base_url)}[/red]")
            continue

        except KeyboardInterrupt:
            console.print("\n[dim]Use 'quit' to exit[/dim]")
            continue

        except EOFError:
            ui.print_goodbye()
            break


def print_help(agent: Agent) -> None:
    """Print help information."""
    yolo_status = "[red]ON[/red]" if agent.permissions.yolo_mode else "[dim]off[/dim]"
    trust_status = "[cyan]ON[/cyan]" if agent.permissions.trust_mode else "[dim]off[/dim]"

    console.print(f"""
[bold]Commands:[/bold]
  quit, exit, q  - Exit the program
  clear          - Clear conversation history
  help           - Show this help message

[bold]Mode Commands:[/bold]
  /yolo          - Toggle YOLO mode (currently {yolo_status})
  /trust         - Toggle trust mode (currently {trust_status})
  /status        - Show current mode status

[bold]Tips:[/bold]
  - Ctrl+J inserts a newline (for multiline input)
  - Ask the AI to read files before editing them
  - Use 'always' when prompted to auto-approve similar operations
  - Create a DEEPSEEK.md file in your project root for project-specific context
""")


def print_status(agent: Agent) -> None:
    """Print current mode status."""
    console.print("\n[bold]Current Status:[/bold]")

    if agent.permissions.yolo_mode:
        console.print("  YOLO Mode:  [bold red]ON[/bold red] (all prompts skipped)")
    else:
        console.print("  YOLO Mode:  [dim]off[/dim]")

    if agent.permissions.trust_mode:
        console.print("  Trust Mode: [cyan]ON[/cyan] (safe ops auto-approved)")
    else:
        console.print("  Trust Mode: [dim]off[/dim]")

    console.print(f"  Model:      [blue]{agent.client.model}[/blue]")
    u = agent.session_usage
    if u["requests"]:
        console.print(
            f"  Tokens:     {u['prompt_tokens']:,} in ({u['cached_tokens']:,} cached), "
            f"{u['completion_tokens']:,} out, {u['requests']} calls"
        )
    console.print()


def create_and_run_agent(
    task: Optional[str],
    model: str,
    trust: bool,
    yolo: bool,
    max_turns: int,
    verbose: bool,
    no_context: bool,
) -> None:
    """Create an agent and run it with the given task or in interactive mode."""
    # Check for API key (config file or env var)
    api_key = get_api_key()
    if not api_key:
        console.print(
            "[yellow]No API key found.[/yellow]\n"
            "Run [bold]deepseek-code login[/bold] to set up your API key.\n"
            "Or set DEEPSEEK_API_KEY environment variable."
        )
        raise typer.Exit(1)

    # Get project context
    context = get_project_context(".")
    context_loaded = context.deepseek_md is not None

    if no_context:
        context.deepseek_md = None
        context_loaded = False

    # Print welcome
    ui.print_welcome(__version__, context.working_dir, context_loaded, yolo_mode=yolo)

    # Create agent
    try:
        client = DeepSeekClient(api_key=api_key, model=model)
        config = AgentConfig(
            max_turns=max_turns,
            trust_mode=trust,
            yolo_mode=yolo,
            verbose=verbose,
        )
        agent = Agent(client=client, context=context, config=config)

    except Exception as e:
        console.print(f"[error]Failed to initialize: {e}[/error]")
        raise typer.Exit(1)

    # Run task or interactive mode
    if task:
        # Single task mode
        try:
            agent.run(task)
        except openai.APIError as err:
            console.print(f"[red]{explain_api_error(err, agent.client.base_url)}[/red]")
            raise typer.Exit(1)
        except KeyboardInterrupt:
            console.print("\n[warning]Interrupted[/warning]")
            raise typer.Exit(130)
    else:
        # Interactive mode
        interactive_loop(agent)


@app.command()
def run(
    task: Optional[str] = typer.Argument(
        None,
        help="Task to execute (if not provided, starts interactive mode)",
    ),
    model: str = typer.Option(
        "deepseek-chat",
        "--model",
        "-m",
        help="Model to use (see DeepSeek's pricing page for current names)",
    ),
    trust: bool = typer.Option(
        False,
        "--trust",
        "-t",
        help="Trust mode: auto-approve safe operations",
    ),
    yolo: bool = typer.Option(
        False,
        "--dangerously-skip-permissions",
        "--yolo",
        help="YOLO mode: skip ALL permission prompts (use with caution!)",
    ),
    max_turns: int = typer.Option(
        50,
        "--max-turns",
        help="Maximum turns per task",
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        "-v",
        help="Verbose output",
    ),
    no_context: bool = typer.Option(
        False,
        "--no-context",
        help="Don't load DEEPSEEK.md context",
    ),
) -> None:
    """
    Run DeepSeek Code with a task or in interactive mode.

    Examples:
        deepseek-code run
        deepseek-code run "Fix the bug in auth.py"
        deepseek-code run --trust "Run the tests"
        deepseek-code run --yolo "Refactor the entire codebase"
    """
    create_and_run_agent(task, model, trust, yolo, max_turns, verbose, no_context)


@app.command()
def init() -> None:
    """Initialize a DEEPSEEK.md file in the current directory."""
    deepseek_md_path = "DEEPSEEK.md"

    if os.path.exists(deepseek_md_path):
        console.print(f"[warning]{deepseek_md_path} already exists[/warning]")
        raise typer.Exit(1)

    template = """# DEEPSEEK.md

## Project Overview
Describe your project here.

## Key Commands
- `make test`: Run tests
- `make lint`: Run linting
- `npm run dev`: Start development server

## Architecture
- `src/`: Source code
- `tests/`: Test files
- `docs/`: Documentation

## Conventions
- List your coding conventions here
- Style guides, patterns to follow

## Known Issues
- Document any known issues or gotchas
"""

    with open(deepseek_md_path, "w") as f:
        f.write(template)

    console.print(f"[success]Created {deepseek_md_path}[/success]")
    console.print("Edit this file to add project-specific context for the AI.")


@app.command()
def history(
    limit: int = typer.Option(20, "--limit", "-n", help="Number of sessions to show"),
) -> None:
    """Show recent conversation history."""
    from .conversation import ConversationStore

    store = ConversationStore()
    sessions = store.list_sessions(limit=limit)

    if not sessions:
        console.print("[dim]No conversation history found.[/dim]")
        return

    console.print("[bold]Recent sessions:[/bold]\n")
    for session in sessions:
        console.print(f"  {session['id']}  {session['timestamp']}")


@app.command()
def version() -> None:
    """Show version information."""
    console.print(f"DeepSeek Code v{__version__}")


@app.command()
def login() -> None:
    """Set up your DeepSeek API key."""
    import getpass

    console.print("\n[bold]DeepSeek Code Login[/bold]\n")

    # Check if already logged in
    existing_key = get_api_key()
    if existing_key:
        console.print("[dim]An API key is already configured.[/dim]")
        overwrite = typer.confirm("Do you want to replace it?", default=False)
        if not overwrite:
            console.print("[dim]Login cancelled.[/dim]")
            raise typer.Exit(0)

    console.print(
        "Get your API key from: "
        "[link=https://platform.deepseek.com/]https://platform.deepseek.com/[/link]\n"
    )

    # Prompt for API key (hidden input)
    try:
        api_key = getpass.getpass("Enter your API key: ").strip()
    except (KeyboardInterrupt, EOFError):
        console.print("\n[dim]Login cancelled.[/dim]")
        raise typer.Exit(0)

    if not api_key:
        console.print("[error]No API key provided.[/error]")
        raise typer.Exit(1)

    # Validate the key
    console.print("[dim]Validating...[/dim]", end=" ")
    try:
        client = DeepSeekClient(api_key=api_key)
        # Make a simple API call to validate
        client.client.models.list()
        console.print("[green]Valid![/green]")
    except Exception as e:
        console.print("[error]Failed[/error]")
        console.print(f"[error]Could not validate API key: {e}[/error]")
        raise typer.Exit(1)

    # Save the key
    set_api_key(api_key)
    console.print("\n[green]API key saved successfully![/green]")
    console.print("You can now run [bold]deepseek-code[/bold] to start.")


@app.command()
def logout() -> None:
    """Remove your stored API key."""
    existing_key = get_api_key()

    if not existing_key:
        console.print("[dim]No API key is currently stored.[/dim]")
        raise typer.Exit(0)

    confirm = typer.confirm("Remove stored API key?", default=False)
    if confirm:
        remove_api_key()
        console.print("[green]API key removed.[/green]")
    else:
        console.print("[dim]Cancelled.[/dim]")


def main():
    """Main entry point - defaults to interactive mode if no args."""
    # If no arguments provided, default to 'run' command
    if len(sys.argv) == 1:
        sys.argv.append("run")
    app()


if __name__ == "__main__":
    main()
