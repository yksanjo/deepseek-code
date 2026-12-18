# Tests

```bash
pytest tests/ -v
```

- `test_permissions.py` — the permission manager: read-only tools are AUTO,
  writes and bash ask, dangerous patterns are DENY in every mode including
  YOLO, and session allow/deny rules match.
- `test_tools.py` — the tool implementations: read, write, edit, glob, grep
  and bash, including error cases.

The agent loop and the streaming tool-call parser are not covered yet.
