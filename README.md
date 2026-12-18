# deepseek-code

A terminal coding agent that runs on the DeepSeek API. It reads your project, edits files and runs commands, asking before anything that changes your machine. You pay DeepSeek's per-token API rates and nothing else.

![deepseek-code fixing a division-by-zero bug in a terminal](assets/demo.gif)

<sub>One real fix: the agent reads `calculator.py`, edits it, and the crash is gone. Recorded with `dsc run --trust`.</sub>

[![CI](https://img.shields.io/github/actions/workflow/status/yksanjo/deepseek-code/ci.yml?branch=main&label=ci)](https://github.com/yksanjo/deepseek-code/actions)
![License](https://img.shields.io/github/license/yksanjo/deepseek-code)
![Last Commit](https://img.shields.io/github/last-commit/yksanjo/deepseek-code)
![Repo Size](https://img.shields.io/github/repo-size/yksanjo/deepseek-code)

```bash
dsc run "the tests in tests/test_auth.py fail, find out why and fix it"
```

## Why

Terminal coding agents are useful, and the bill adds up. deepseek-code gives you the same loop (read, search, edit, run, repeat) on DeepSeek's API, which is priced per token and costs a fraction of most frontier models. See DeepSeek's [current pricing](https://api-docs.deepseek.com/quick_start/pricing). It is about 2,700 lines of Python, MIT licensed, and easy to read end to end.

## Install

Python 3.10 or newer.

```bash
pip install git+https://github.com/yksanjo/deepseek-code
```

This installs two commands, `deepseek-code` and the short alias `dsc`.

## Set your API key once

Get a key at [platform.deepseek.com](https://platform.deepseek.com/), then:

```bash
deepseek-code login    # prompts for the key and saves it to ~/.deepseek-code/config.json
deepseek-code logout   # removes the saved key
```

`DEEPSEEK_API_KEY` in the environment, or in a `.env` file, takes priority over the saved key.

## Use

```bash
dsc run                                # interactive session
dsc run "add type hints to utils.py"   # one task, then exit
dsc run --model deepseek-flash "..."   # pick a model
dsc init                               # create DEEPSEEK.md for project context
dsc history                            # recent sessions
```

In a session, type `help` for commands, `clear` to start over, `quit` to leave. Ctrl+J adds a newline.

## What the agent can do

| Tool | What it does | Asks first? |
| --- | --- | --- |
| `read_file`, `glob`, `grep` | Read and search the project | No |
| `write_file`, `edit_file` | Create or change files | Yes |
| `bash` | Run a shell command | Yes. Destructive patterns such as `rm -rf /`, `sudo`, `curl … \| sh` and fork bombs are always blocked |

Permission modes:

- **Default:** asks before every write and command. Answer `always` to approve similar operations for the rest of the session.
- **`--trust` / `-t`:** auto-approves ordinary writes and commands.
- **`--yolo`:** skips every prompt. Use it only in a throwaway container or VM.

In every mode, including `--yolo`, the destructive patterns above are refused.

## Token use

deepseek-code is built to keep API spend low:

- After each request it prints the tokens it used, including how much DeepSeek served from its context cache, which is billed at a fraction of the normal input price. Type `status` for the session total.
- `read_file` returns 400 lines at a time unless asked for more, and very long lines are shortened.
- Command output and other tool results are capped, keeping the start and the end, where errors usually are.
- The system prompt tells the model to search before reading, read only the lines it needs, and keep replies short.

## Project context

Put a `DEEPSEEK.md` in your project root (or run `dsc init`) with build commands, conventions and gotchas. It is loaded into every session; `--no-context` turns it off.

## Configuration

| Setting | How |
| --- | --- |
| API key | `deepseek-code login`, or `DEEPSEEK_API_KEY` |
| Model | `--model` / `-m` (default `deepseek-chat`) |
| API endpoint | `DEEPSEEK_BASE_URL` (default `https://api.deepseek.com`). Any OpenAI-compatible endpoint with tool calling should work |
| Turn limit | `--max-turns` (default 50) |

## Develop

```bash
git clone https://github.com/yksanjo/deepseek-code && cd deepseek-code
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for how the agent loop, tools and permissions fit together, and [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## Status

Beta (0.1.0). Not yet on PyPI. Issues and pull requests are welcome.

## License

MIT
