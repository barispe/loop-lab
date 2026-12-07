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


def test_cli_default_is_matrix_of_live_cells(tmp_path, capsys):
    assert main(["--out", str(tmp_path)]) == 0
    data = json.loads((tmp_path / "traces.json").read_text(encoding="utf-8"))
    cells = sorted((p.parent.parent.parent.parent.name, p.parent.name)
                   for p in TASKS.glob("*/recordings/live/*/trace.json"))
    assert sorted((t["task"], t["cell"]) for t in data) == cells
    html = (tmp_path / "report.html").read_text(encoding="utf-8")
    assert "experiment matrix" in html and "<script" not in html.lower()


def test_cli_replay_one_cell(tmp_path):
    assert main(["--out", str(tmp_path), "--source", "live/sonnet-spec", "--task", "roman"]) == 0
    html = (tmp_path / "report.html").read_text(encoding="utf-8")
    assert "replay of live/sonnet-spec recordings" in html


def test_cli_synthetic_source_skips_tasks_without_synthetic(tmp_path, capsys):
    assert main(["--out", str(tmp_path), "--source", "synthetic"]) == 0
    data = json.loads((tmp_path / "traces.json").read_text(encoding="utf-8"))
    assert sorted(t["task"] for t in data) == sorted(NAMES)
    assert "Synthetic recordings are hand-written" in (tmp_path / "report.html").read_text(encoding="utf-8")


def test_cli_single_task(tmp_path):
    assert main(["--out", str(tmp_path), "--task", "roman", "--source", "synthetic"]) == 0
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


def _fake(task, iters, stop, held_first, held_final, total=4):
    its = [{"i": i + 1, "visible": {"passed": 1, "total": 1, "failures": []},
            "heldout": {"passed": held_first if i == 0 else held_final, "total": total, "failures": []}}
           for i in range(iters)]
    return {"task": task, "iterations": its, "stop_reason": stop,
            "final_visible": its[-1]["visible"], "final_heldout": its[-1]["heldout"]}


def test_classify_labels():
    from loop_lab.report import classify
    assert classify(_fake("a", 1, "visible_tests_pass", 4, 4))[1] == "first try"
    assert classify(_fake("a", 3, "visible_tests_pass", 1, 4))[1] == "fixed in 3"
    assert classify(_fake("a", 2, "visible_tests_pass", 1, 2))[1] == "overfit"
    assert classify(_fake("a", 2, "no_progress", 1, 1))[1] == "stalled"
    assert classify(_fake("a", 5, "max_iters", 1, 1))[1] == "budget out"


def test_headline_is_computed_from_data():
    from loop_lab.report import column_stats, headline
    stats = {"haiku-blind": column_stats([_fake("a", 3, "visible_tests_pass", 0, 4),
                                          _fake("b", 2, "visible_tests_pass", 1, 2)]),
             "haiku-spec": column_stats([_fake("a", 1, "visible_tests_pass", 4, 4)])}
    lines = headline(stats)
    assert lines[0] == ("With the written spec, 1 of 1 runs passed every held-out test. Blind (tests only), "
                        "2 of 2 runs passed every visible test but only 1 passed every held-out test.")
    assert lines[1].startswith("The feedback loop raised haiku · blind from 0/2 to 1/2")
    assert "1 of 2 blind runs, 0 of 1 spec runs" in lines[2]
    flat = headline({"x-spec": column_stats([_fake("a", 1, "visible_tests_pass", 4, 4)])})
    assert flat[0].startswith("The feedback loop did not raise")


def test_render_matrix_marks_missing_cells():
    from loop_lab.report import render_matrix
    page = render_matrix({"a": {"haiku-spec": _fake("a", 1, "visible_tests_pass", 4, 4)},
                          "b": {"haiku-spec": _fake("b", 1, "visible_tests_pass", 4, 4),
                                "sonnet-spec": _fake("b", 2, "visible_tests_pass", 2, 4)}})
    assert "not run" in page and "fixed in 2" in page and "first try" in page
