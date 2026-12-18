"""Tests for the limits that keep token use down."""

import tempfile
from pathlib import Path
from types import SimpleNamespace

from deepseek_code.agent import MAX_TOOL_RESULT_CHARS, _cap_result
from deepseek_code.llm import _usage_dict
from deepseek_code.tools.file_tools import DEFAULT_READ_LINES, ReadFileTool


def _write(lines):
    f = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False)
    f.write("\n".join(lines))
    f.close()
    return f.name


def test_read_file_defaults_to_a_window():
    path = _write([f"line {i}" for i in range(1, 1001)])
    out = ReadFileTool().execute(path=path).output
    assert f"line {DEFAULT_READ_LINES}" in out
    assert f"line {DEFAULT_READ_LINES + 1}\n" not in out
    assert f"of 1000. Use offset={DEFAULT_READ_LINES + 1}" in out
    Path(path).unlink()


def test_read_file_small_file_has_no_note():
    path = _write(["a", "b"])
    out = ReadFileTool().execute(path=path).output
    assert "showing lines" not in out
    Path(path).unlink()


def test_read_file_caps_long_lines():
    path = _write(["x" * 5000])
    out = ReadFileTool().execute(path=path).output
    assert "(5000 chars)" in out
    assert len(out) < 1000
    Path(path).unlink()


def test_cap_result_keeps_head_and_tail():
    text = "HEAD" + "x" * (MAX_TOOL_RESULT_CHARS * 2) + "TAIL"
    capped = _cap_result(text)
    assert capped.startswith("HEAD") and capped.endswith("TAIL")
    assert len(capped) < MAX_TOOL_RESULT_CHARS + 100
    assert _cap_result("short") == "short"


def test_usage_reads_deepseek_cache_hits():
    u = SimpleNamespace(prompt_tokens=1000, completion_tokens=50, prompt_cache_hit_tokens=800)
    assert _usage_dict(u) == {
        "prompt_tokens": 1000,
        "cached_tokens": 800,
        "completion_tokens": 50,
        "requests": 1,
    }


def test_usage_reads_openai_style_cache_details():
    u = SimpleNamespace(
        prompt_tokens=10,
        completion_tokens=2,
        prompt_tokens_details=SimpleNamespace(cached_tokens=4),
    )
    assert _usage_dict(u)["cached_tokens"] == 4
