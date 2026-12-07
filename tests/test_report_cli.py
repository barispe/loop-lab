import json

import pytest

from loop_lab.__main__ import main
from loop_lab.loop import Task, run_loop
from loop_lab.model import ReplayModel
from loop_lab.report import render
from conftest import TASKS

NAMES = ("roman", "slugify", "duration")


@pytest.fixture(scope="module")
def traces():
    out = []
    for n in NAMES:
        t = Task.load(TASKS / n)
        out.append(run_loop(t, ReplayModel(t.attempts("synthetic"))).to_dict())
    return out


def test_render(traces):
    html = render(traces, "replay")
    assert html.startswith("<!DOCTYPE html>")
    for n in NAMES:
        assert n in html
    assert "Overfit" in html
    assert "Did not converge" in html
    assert "Held-out tests agree" in html
    assert "<script" not in html.lower()


def test_render_escapes_messages(traces):
    t = json.loads(json.dumps(traces[0]))
    t["iterations"][0]["visible"]["failures"] = [{"test": "t", "message": "<script>alert(1)</script>"}]
    html = render([t], "<b>mode</b>")
    assert "<script" not in html.lower() and "&lt;script&gt;" in html and "&lt;b&gt;mode" in html


def test_cli_all(tmp_path, capsys):
    assert main(["--out", str(tmp_path)]) == 0
    assert (tmp_path / "report.html").is_file()
    data = json.loads((tmp_path / "traces.json").read_text(encoding="utf-8"))
    all_tasks = sorted(p.name for p in TASKS.iterdir() if (p / "spec.md").exists())
    assert sorted(t["task"] for t in data) == all_tasks
    assert "roman" in capsys.readouterr().out
    html = (tmp_path / "report.html").read_text(encoding="utf-8")
    assert "replay of live recordings" in html


def test_cli_synthetic_source_skips_tasks_without_synthetic(tmp_path, capsys):
    assert main(["--out", str(tmp_path), "--source", "synthetic"]) == 0
    data = json.loads((tmp_path / "traces.json").read_text(encoding="utf-8"))
    assert sorted(t["task"] for t in data) == sorted(NAMES)
    assert "Synthetic recordings are hand-written" in (tmp_path / "report.html").read_text(encoding="utf-8")


def test_cli_single_task(tmp_path):
    assert main(["--out", str(tmp_path), "--task", "roman"]) == 0
    data = json.loads((tmp_path / "traces.json").read_text(encoding="utf-8"))
    assert [t["task"] for t in data] == ["roman"]
    html = (tmp_path / "report.html").read_text(encoding="utf-8")
    assert "slugify" not in html


def test_cli_unknown_task_returns_2(tmp_path):
    assert main(["--out", str(tmp_path), "--task", "nope"]) == 2


def test_cli_live_without_key(tmp_path, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert main(["--out", str(tmp_path), "--live"]) == 2
    assert not (tmp_path / "report.html").exists()
