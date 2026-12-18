# Roadmap

Near-term work, roughly in order.

## Next

- **Publish to PyPI** so the install is `pip install deepseek-code` instead of
  a git URL.
- **Recheck the default model.** The CLI defaults to `deepseek-chat`, which
  DeepSeek's pricing page no longer lists (it lists `deepseek-flash` and
  `deepseek-v4-pro`). The alias still works today; if it stops, change the
  default in `llm.py` and `cli.py`.
- **Terminal GIF** at the top of the README: one real fix, about 20 seconds.

## Later

- **MCP tool support** — load tools from an MCP server.
- **`/cost`** — show token usage and estimated spend for the session.
- **`/load`** — load a file into the conversation by path.
- **Tab completion** for file paths in the REPL.
- **More tests** — the permission and tool layers are covered; the agent loop
  and streaming parser are not.

## Known issues

- No streaming usage numbers: the streaming path returns an empty `usage`
  dict, so per-session token counts are only accurate for non-streaming calls.
- `history` lists saved sessions but there is no command to resume one.
