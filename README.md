# deepseek-code

A small, readable terminal coding agent for the DeepSeek API. It reads and
searches your project, edits files and runs commands — the same loop as the
big terminal agents, billed at DeepSeek's per-token rates.

```bash
pip install git+https://github.com/yksanjo/deepseek-code
deepseek-code login          # paste your key once, saved to ~/.deepseek-code/config.json
deepseek-code run "list the files here"
```

[![CI](https://img.shields.io/github/actions/workflow/status/yksanjo/deepseek-code/ci.yml?branch=main&label=ci)](https://github.com/yksanjo/deepseek-code/actions)
[![License](https://img.shields.io/github/license/yksanjo/deepseek-code)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](pyproject.toml)
![Status](https://img.shields.io/badge/status-beta-orange)

---

## What it is

A terminal coding assistant that talks to the DeepSeek API and runs an agent
loop with file, search and bash tools. The architecture mirrors Claude Code: an
agent turns LLM tool calls into local file edits, shell commands and codebase
searches, gated by a permission system.

It is intentionally a thin, hackable CLI — a starting point you can fork and
extend, not a SaaS product. About 2,700 lines of Python across 14 modules.

## Why

- **Cost.** You pay DeepSeek's per-token rates and nothing else. See
  [DeepSeek's pricing page](https://api-docs.deepseek.com/quick_start/pricing)
  for current numbers — rates and model names change often.
- **Self-hostable.** Bring your own key. No backend, no account.
- **Hackable.** Add a new tool by dropping a file into `deepseek_code/tools/`.

## Honest limitations

- **Quality gap vs frontier models.** DeepSeek models are excellent for the
  price, but on complex multi-file refactors they trail the frontier models.
  Pick deliberately.
- **Beta.** Not safe for unattended use on production code. Permission prompts
  default to "ask for every action."
- **Tooling surface is small.** File read/write/edit, search and bash. No MCP
  support yet, no IDE integration.
- **Not on PyPI yet.** Install from git for now.

## Install

Requires Python 3.10+.

```bash
pip install git+https://github.com/yksanjo/deepseek-code
```

Or from a clone:

```bash
git clone https://github.com/yksanjo/deepseek-code.git
cd deepseek-code
pip install -e .
```

## Set your API key

Get a key from https://platform.deepseek.com/ and store it once:

```bash
deepseek-code login    # prompts for your key and saves it to ~/.deepseek-code/config.json
deepseek-code logout   # removes the stored key
```

Alternatively, set the `DEEPSEEK_API_KEY` environment variable (it takes
priority over the stored key).

## Use

```bash
deepseek-code run                       # interactive mode
deepseek-code run "Fix the bug in auth.py"
deepseek-code run --trust "Run the tests"
deepseek-code run --yolo "Refactor the codebase"
```

`deepseek-code` with no arguments starts interactive mode.

In an interactive session:

- Type a request and press Enter. `Ctrl+J` inserts a newline.
- The agent proposes tool calls (read file, edit file, run bash, etc.); you
  confirm or deny each one unless you've enabled trust.
- `quit`, `exit` or `q` exits. `clear` resets the conversation.

### Permission modes

| Mode | Flag | What it does |
|---|---|---|
| Default | — | Asks before every write and shell command |
| Trust | `--trust` | Auto-approves safe operations; still asks for the rest |
| YOLO | `--yolo` | Skips all prompts |

Destructive commands (`rm -rf /`, `sudo`, `curl \| sh`, fork bombs, disk
writes) are refused in **every** mode, including YOLO.

In interactive mode, `/trust`, `/yolo` and `/status` toggle and show the modes.

## Token use

deepseek-code is built to keep API spend low:

- After each request it prints the tokens it used, including how much DeepSeek served from its context cache, which is billed at a fraction of the normal input price. Type `status` for the session total.
- `read_file` returns 400 lines at a time unless asked for more, and very long lines are shortened.
- Command output and other tool results are capped, keeping the start and the end, where errors usually are.
- The system prompt tells the model to search before reading, read only the lines it needs, and keep replies short.

### Project context

Create a `DEEPSEEK.md` in your project root for project-specific context:

```bash
deepseek-code init
```

The agent loads it into the system prompt. Use `--no-context` to skip it.

### Other endpoints

`DEEPSEEK_BASE_URL` points the client at any OpenAI-compatible endpoint with
tool calling, so it should work with local servers too:

```bash
export DEEPSEEK_BASE_URL=http://localhost:11434/v1
export DEEPSEEK_MODEL=qwen2.5-coder
```

## Architecture

```
deepseek_code/
├── cli.py          # Typer entry point, interactive REPL
├── agent.py        # Agent loop: LLM → tool calls → results → LLM
├── llm.py          # DeepSeek API client (OpenAI-compatible)
├── conversation.py # Message history, system prompt assembly
├── context.py      # Project context (cwd, git branch, DEEPSEEK.md)
├── permissions.py  # Per-tool-call permission checks
├── ui.py           # Rich-based terminal UI
└── tools/
    ├── base.py
    ├── file_tools.py    # read_file / write_file / edit_file
    ├── search_tools.py  # glob / grep
    └── bash_tool.py     # shell execution
```

## Extending

Add a new tool by subclassing `Tool` in `tools/base.py`, registering it in
`tools/__init__.py`'s `create_default_registry()`, and giving it a JSON schema
for arguments. The agent picks it up automatically on the next run.

## Contributing

PRs welcome. See `CONTRIBUTING.md` for the workflow. Tests live in `tests/`;
run with `pytest`.

## License

MIT. See `LICENSE`.

## Disclosures

This project was developed with assistance from AI coding tools. The agent
architecture is consciously modeled after Anthropic's Claude Code; this is not
an Anthropic product.
