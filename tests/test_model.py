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
