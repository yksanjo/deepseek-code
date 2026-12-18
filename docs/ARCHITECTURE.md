# Architecture

deepseek-code is a single Python package with no backend. The CLI runs in your
terminal, talks to the DeepSeek API over HTTPS, and executes tools locally.

## The loop

```
user prompt
    │
    ▼
┌─────────────────────────────────────────────┐
│ agent.py: Agent.chat()                      │
│                                             │
│  1. build messages (system + history)       │
│  2. llm.py: chat_stream() → content +       │
│     tool_calls                              │
│  3. for each tool call:                     │
│       permissions.py: check_permission()    │
│       tools/: execute()                     │
│       append result to history              │
│  4. repeat until no tool calls or           │
│     max_turns reached                       │
└─────────────────────────────────────────────┘
    │
    ▼
assistant reply
```

## Modules

| Module | Responsibility |
|---|---|
| `cli.py` | Typer entry point. `run`, `init`, `history`, `version`, `login`, `logout`. Interactive REPL with prompt-toolkit history. |
| `agent.py` | The agent loop. Owns the conversation, calls the LLM, dispatches tool calls, enforces `max_turns`. |
| `llm.py` | `DeepSeekClient` — an OpenAI SDK client pointed at `DEEPSEEK_BASE_URL`. Handles streaming and tool-call parsing. |
| `conversation.py` | Message history and system prompt assembly. |
| `context.py` | Project context: working directory, git branch, `DEEPSEEK.md`. |
| `permissions.py` | `PermissionManager` — decides AUTO / ASK / DENY per tool call. |
| `ui.py` | Rich-based terminal output: banner, streaming text, permission prompts. |
| `tools/` | Tool implementations and the registry. |

## Tools

| Tool | Permission | What it does |
|---|---|---|
| `read_file` | AUTO | Read a file, optionally a line range |
| `glob` | AUTO | Find files by pattern |
| `grep` | AUTO | Regex search across files |
| `write_file` | ASK | Write a file |
| `edit_file` | ASK | Replace a unique string in a file |
| `bash` | ASK | Run a shell command |

Read-only tools are always allowed. Writes and shell commands ask unless trust
or YOLO mode is on.

## Permissions

`PermissionManager.check_permission()` returns one of three levels:

- **AUTO** — run without asking.
- **ASK** — prompt the user.
- **DENY** — refuse, in every mode.

`DENY` comes from a list of dangerous bash patterns (`rm -rf /`, `sudo`,
`curl | sh`, fork bombs, disk writes). YOLO mode skips prompts but still
consults that list, so destructive commands are refused even with
`--dangerously-skip-permissions`.

## Dependencies

`openai` (API client), `typer` (CLI), `rich` (output), `prompt-toolkit`
(REPL input), `pydantic` (validation), `python-dotenv` (`.env` loading).
