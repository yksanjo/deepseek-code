"""Rich terminal UI components."""

import json
from contextlib import contextmanager
from typing import Any

from rich.console import Console
from rich.live import Live
from rich.markdown import Markdown
from rich.prompt import Prompt
from rich.text import Text
from rich.theme import Theme

# Custom theme
THEME = Theme(
    {
        "info": "cyan",
        "warning": "yellow",
        "error": "red bold",
        "success": "green",
        "tool": "blue",
        "path": "magenta",
        "logo": "bold cyan",
        "logo.accent": "bold blue",
    }
)

console = Console(theme=THEME)


# ASCII Art Logo
LOGO = r"""
[bold cyan]  ____                 ____            _       [/bold cyan]
[bold cyan] |  _ \  ___  ___ _ __/ ___|  ___  ___| | __   [/bold cyan]
[bold cyan] | | | |/ _ \/ _ \ '_ \___ \ / _ \/ _ \ |/ /   [/bold cyan]
[bold cyan] | |_| |  __/  __/ |_) |__) |  __/  __/   <    [/bold cyan]
[bold cyan] |____/ \___|\___| .__/____/ \___|\___|_|\_\   [/bold cyan]
[bold blue]   ____          |_|  _                        [/bold blue]
[bold blue]  / ___|___   __| | ___                        [/bold blue]
[bold blue] | |   / _ \ / _` |/ _ \                       [/bold blue]
[bold blue] | |__| (_) | (_| |  __/                       [/bold blue]
[bold blue]  \____\___/ \__,_|\___|                       [/bold blue]
"""

LOGO_SMALL = r"""
[bold cyan]╔═══════════════════════════════════════╗[/bold cyan]
[bold cyan]║[/bold cyan]  [bold white]DeepSeek Code[/bold white] [dim]- AI Coding Assistant[/dim]  [bold cyan]║[/bold cyan]
[bold cyan]╚═══════════════════════════════════════╝[/bold cyan]
"""

LOGO_MINIMAL = r"""
[bold cyan]▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄[/bold cyan]
[bold cyan]█[/bold cyan] [bold white]⚡ DeepSeek Code[/bold white]                        [bold cyan]█[/bold cyan]
[bold cyan]█[/bold cyan] [dim]AI-powered coding assistant[/dim]            [bold cyan]█[/bold cyan]
[bold cyan]▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀[/bold cyan]
"""

FISH_LOGO = r"""
[bold cyan]        ___[/bold cyan]
[bold cyan]      /`   `'.[/bold cyan]
[bold blue]     /  _ _   \[/bold blue]    [bold white]DeepSeek Code[/bold white]
[bold blue]    | (@)(@)   |[/bold blue]   [dim]v{version}[/dim]
[bold cyan]    |    >    |[/bold cyan]
[bold cyan]     \  .__,  /[/bold cyan]    [dim]AI Coding Assistant[/dim]
[bold blue]      '.___.'[/bold blue]
"""


def print_banner(version: str) -> None:
    """Print the ASCII art banner."""
    console.print()
    console.print(LOGO)
    console.print(f"                    [dim]v{version}[/dim]")
    console.print()


def print_welcome(
    version: str, working_dir: str, context_loaded: bool = False, yolo_mode: bool = False
) -> None:
    """Print welcome message with ASCII art."""
    # Print the banner
    print_banner(version)

    # Print YOLO mode warning if enabled
    if yolo_mode:
        console.print()
        console.print("[bold red]  ⚠️  YOLO MODE ENABLED ⚠️[/bold red]")
        console.print("[yellow]  All permission prompts will be skipped![/yellow]")
        console.print("[dim]  (Dangerous operations like rm -rf / are still blocked)[/dim]")
        console.print()

    # Print status info
    console.print(f"  [dim]Directory:[/dim] [path]{working_dir}[/path]")
    if context_loaded:
        console.print("  [dim]Context:[/dim]   [success]DEEPSEEK.md loaded[/success]")
    console.print()
    console.print(
        "  [dim]Type[/dim] [bold]help[/bold] [dim]for commands,[/dim] [bold]quit[/bold] [dim]to exit[/dim]"
    )
    console.print()
    console.print("[dim]─" * 50 + "[/dim]")
    console.print()


def print_assistant_message(content: str) -> None:
    """Print assistant's text response with markdown rendering."""
    if content:
        md = Markdown(content)
        console.print(md)
        console.print()


_current_live: Live | None = None


def print_stream_chunk(chunk: str) -> None:
    """Print a streaming chunk of text (no newline, immediate flush)."""
    global _current_live
    # Stop the whale animation if it's running
    if _current_live is not None:
        _current_live.stop()
        _current_live = None
    print(chunk, end="", flush=True)


def end_stream() -> None:
    """End a streaming response (add newlines)."""
    print()
    print()


def print_tool_call(tool_name: str, tool_input: dict[str, Any]) -> None:
    """Print a tool call being made."""
    icon = get_tool_icon(tool_name)

    if tool_name == "bash":
        cmd = tool_input.get("command", "")
        console.print(f"{icon} [tool]bash[/tool]: {cmd}")
    elif tool_name == "read_file":
        path = tool_input.get("path", "")
        console.print(f"{icon} [tool]read_file[/tool]: [path]{path}[/path]")
    elif tool_name == "write_file":
        path = tool_input.get("path", "")
        console.print(f"{icon} [tool]write_file[/tool]: [path]{path}[/path]")
    elif tool_name == "edit_file":
        path = tool_input.get("path", "")
        old_preview = tool_input.get("old_str", "")[:50]
        console.print(f"{icon} [tool]edit_file[/tool]: [path]{path}[/path]")
        if old_preview:
            console.print(f'   old: "{old_preview}..."')
    elif tool_name == "glob":
        pattern = tool_input.get("pattern", "")
        console.print(f"{icon} [tool]glob[/tool]: {pattern}")
    elif tool_name == "grep":
        pattern = tool_input.get("pattern", "")
        path = tool_input.get("path", ".")
        console.print(f"{icon} [tool]grep[/tool]: '{pattern}' in [path]{path}[/path]")
    else:
        console.print(f"{icon} [tool]{tool_name}[/tool]: {json.dumps(tool_input)}")


def get_tool_icon(tool_name: str) -> str:
    """Get icon for a tool."""
    icons = {
        "read_file": "[cyan]>[/cyan]",
        "write_file": "[yellow]>[/yellow]",
        "edit_file": "[yellow]>[/yellow]",
        "bash": "[green]$[/green]",
        "glob": "[blue]>[/blue]",
        "grep": "[blue]>[/blue]",
    }
    return icons.get(tool_name, "[white]>[/white]")


def print_tool_result(result: str, success: bool = True, truncate: int = 500) -> None:
    """Print tool execution result."""
    if not result:
        return

    # Truncate for display
    display = result
    if len(result) > truncate:
        display = result[:truncate] + f"\n... ({len(result)} chars total)"

    if success:
        # Indent the output
        lines = display.split("\n")
        for line in lines:
            console.print(f"   {line}", highlight=False)
    else:
        console.print(f"   [error]{display}[/error]")


def print_error(message: str) -> None:
    """Print an error message."""
    console.print(f"[error]Error: {message}[/error]")


def print_success(message: str) -> None:
    """Print a success message."""
    console.print(f"[success]{message}[/success]")


def print_warning(message: str) -> None:
    """Print a warning message."""
    console.print(f"[warning]{message}[/warning]")


def print_info(message: str) -> None:
    """Print an info message."""
    console.print(f"[info]{message}[/info]")


def ask_permission(prompt: str, options: list[str] | None = None) -> str:
    """
    Ask user for permission.

    Args:
        prompt: The permission prompt to show
        options: List of options (default: y/n/always)

    Returns:
        User's choice as a string
    """
    if options is None:
        options = ["y", "n", "always"]

    options_str = "/".join(options)
    console.print(f"\n[warning]Permission required:[/warning] {prompt}")

    while True:
        choice = Prompt.ask(f"Allow? [{options_str}]", default="n").lower().strip()

        # Handle common inputs
        if choice in ("y", "yes"):
            return "y"
        elif choice in ("n", "no"):
            return "n"
        elif choice in ("a", "always"):
            return "always"
        elif choice in options:
            return choice
        else:
            console.print(f"Please enter one of: {options_str}")


def get_user_input(prompt: str = "> ") -> str:
    """Get input from user with nice prompt."""
    try:
        return Prompt.ask(f"[bold cyan]{prompt}[/bold cyan]")
    except (EOFError, KeyboardInterrupt):
        return ""


class SwimmingWhale:
    """Animated swimming whale for thinking indicator."""

    # Whale frames (swimming animation)
    WHALE_FRAMES = [
        # Frame 1 - tail up
        [
            r"        .        ",
            r'       ":"       ',
            r'   ___:____     |"\/"|',
            r"  ,'        `.    \  /",
            r"  |  O        \___/  |",
        ],
        # Frame 2 - tail middle
        [
            r"                 ",
            r"        .        ",
            r'   ___:____     |"\/"|',
            r"  ,'        `.    \  /",
            r"  |  O        \___/  |",
        ],
        # Frame 3 - tail down
        [
            r"                 ",
            r"        :        ",
            r'   ___:____     |"\/"|',
            r"  ,'        `.    \  /",
            r"  |  O        \___/  |",
        ],
    ]

    # Wave animation frames
    WAVES = [
        "~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~",
        "^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^",
        "~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~",
        "^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^~^",
    ]

    # Bubble frames
    BUBBLES = ["°", "o", "O", "o", "°", " "]

    def __init__(self, width: int = 40):
        self.width = width
        self.position = 0
        self.direction = 1  # 1 = right, -1 = left
        self.frame = 0

    def get_frame(self) -> str:
        """Get the current animation frame as a Rich markup string."""
        whale_frame = self.WHALE_FRAMES[self.frame % len(self.WHALE_FRAMES)]
        wave = self.WAVES[self.frame % len(self.WAVES)]
        bubble = self.BUBBLES[self.frame % len(self.BUBBLES)]

        # Calculate padding for swimming effect
        padding = " " * self.position

        # Build the frame
        lines = []

        # Add bubbles above whale
        bubble_padding = " " * (self.position + 8)
        lines.append(f"{bubble_padding}[dim]{bubble}[/dim]")

        # Add whale body with padding
        for line in whale_frame:
            lines.append(f"[cyan]{padding}{line}[/cyan]")

        # Add animated wave line (full width)
        lines.append(f"[blue]{wave}[/blue]")

        # Add thinking text
        dots = "." * ((self.frame % 4) + 1)
        lines.append(f"[dim]  Thinking{dots.ljust(4)}[/dim]")

        return "\n".join(lines)

    def update(self) -> None:
        """Update animation state."""
        self.position += self.direction

        # Bounce off edges
        max_pos = self.width - 24
        if self.position >= max_pos:
            self.direction = -1
        elif self.position <= 0:
            self.direction = 1

        self.frame += 1

    def __rich__(self) -> Text:
        """Rich protocol for rendering."""
        self.update()
        return Text.from_markup(self.get_frame())


@contextmanager
def print_thinking():
    """Show a swimming whale while thinking. Context manager that tracks the Live object."""
    global _current_live
    whale = SwimmingWhale(width=35)
    live = Live(
        whale,
        console=console,
        refresh_per_second=8,
        transient=True,
    )
    _current_live = live
    try:
        with live:
            yield
    finally:
        _current_live = None


def print_token_usage(prompt_tokens: int, completion_tokens: int, total_tokens: int) -> None:
    """Print token usage information."""
    console.print(
        f"\n[dim]Tokens: {prompt_tokens} prompt + {completion_tokens} completion = {total_tokens} total[/dim]"
    )


def print_usage(task: dict[str, int], session: dict[str, int]) -> None:
    """Print tokens used by the last request and by the session so far."""
    if not task.get("requests"):
        return

    def line(u: dict[str, int]) -> str:
        cached = u["cached_tokens"]
        share = f", {cached * 100 // u['prompt_tokens']}% cached" if u["prompt_tokens"] else ""
        return f"{u['prompt_tokens']:,} in{share} · {u['completion_tokens']:,} out"

    console.print(
        f"[dim]Tokens: {line(task)} ({task['requests']} calls) | session: {line(session)}[/dim]"
    )


def print_goodbye() -> None:
    """Print goodbye message."""
    console.print("\n[cyan]Goodbye![/cyan]\n")
