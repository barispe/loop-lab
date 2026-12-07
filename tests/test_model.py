import json
import pytest

from loop_lab.model import AnthropicModel, ReplayModel, extract_code


def test_extract_fenced_python():
    assert extract_code("Here:\n```python\nx = 1\n```\nbye") == "x = 1\n"


def test_extract_fenced_plain_and_last_block():
    assert extract_code("```\na\n```\ntext\n```python\nb\n```") == "b\n"


def test_extract_unfenced():
    assert extract_code("  x = 2  ") == "x = 2\n"


def test_anthropic_requires_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="ANTHROPIC_API_KEY"):
        AnthropicModel()


def test_replay_sticks_on_last_and_records_prompts():
    m = ReplayModel(["a", "b"])
    assert [m.generate("p1"), m.generate("p2"), m.generate("p3")] == ["a", "b", "b"]
    assert m.prompts == ["p1", "p2", "p3"] and m.calls == 3


def test_replay_empty_rejected():
    with pytest.raises(ValueError):
        ReplayModel([])


def test_claude_cli_command_has_no_tools_and_parses_reply(monkeypatch):
    import subprocess
    from loop_lab.model import ClaudeCliModel

    seen = {}

    def fake_run(cmd, **kw):
        seen["cmd"], seen["input"] = cmd, kw["input"]
        out = json.dumps({"result": "```python\nx = 1\n```", "is_error": False,
                          "usage": {"input_tokens": 3, "output_tokens": 4}, "modelUsage": {"claude-sonnet-5-5": {}}})
        return subprocess.CompletedProcess(cmd, 0, stdout="warning line\n" + out, stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)
    m = ClaudeCliModel(exe="claude")
    assert m.generate("PROMPT") == "x = 1\n"
    cmd = seen["cmd"]
    assert cmd[cmd.index("--tools") + 1] == "" and "--no-session-persistence" in cmd
    assert cmd[cmd.index("--model") + 1] == "sonnet" and seen["input"] == "PROMPT"
    assert m.last_meta["usage"]["output_tokens"] == 4 and m.last_meta["usage"]["models"] == ["claude-sonnet-5-5"]


def test_claude_cli_error_raises(monkeypatch):
    import subprocess
    from loop_lab.model import ClaudeCliModel
    monkeypatch.setattr(subprocess, "run", lambda cmd, **kw: subprocess.CompletedProcess(
        cmd, 1, stdout=json.dumps({"is_error": True, "result": "not logged in"}), stderr=""))
    with pytest.raises(RuntimeError, match="not logged in"):
        ClaudeCliModel(exe="claude").generate("p")
