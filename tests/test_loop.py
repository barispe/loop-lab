import json
import pytest

from loop_lab.loop import Task, run_loop, build_prompt
from loop_lab.model import ReplayModel
from loop_lab.verifier import Verdict
from conftest import GOOD, TASKS

VIS_ONE = "def test_v1(): eq(add(1, 2), 3, 'v1')\n"
HELD_SECRET = "def test_secret_heldout_name(): eq(add(40, 2), 4242, 'SECRET_MARKER_XYZ')\n"
BAD = "def add(a, b):\n    return 0\n"


def test_visible_pass_first_try(make_task):
    task = make_task(VIS_ONE, HELD_SECRET, [GOOD])
    tr = run_loop(task, ReplayModel(task.recording))
    assert tr.stop_reason == "visible_tests_pass"
    assert len(tr.iterations) == 1
    assert tr.final_visible["passed"] == 1
    assert tr.final_heldout["passed"] == 0  # overfit visible, held-out fails


def test_no_progress(make_task):
    task = make_task(VIS_ONE, HELD_SECRET, [BAD, BAD, GOOD])
    m = ReplayModel(task.recording)
    tr = run_loop(task, m, max_iters=5)
    assert tr.stop_reason == "no_progress"
    assert len(tr.iterations) == 2
    assert m.calls == 2


def test_max_iters_when_failing_set_changes(make_task):
    vis = "def test_a(): eq(add(1, 1), 2)\ndef test_b(): eq(add(2, 2), 4)\ndef test_c(): eq(add(3, 3), 6)\n"
    # attempt k fails a different single test each time
    a1 = "def add(a, b):\n    return 0 if a == 1 else a + b\n"
    a2 = "def add(a, b):\n    return 0 if a == 2 else a + b\n"
    a3 = "def add(a, b):\n    return 0 if a == 3 else a + b\n"
    task = make_task(vis, VIS_ONE, [a1, a2, a3, GOOD])
    tr = run_loop(task, ReplayModel(task.recording), max_iters=3)
    assert tr.stop_reason == "max_iters"
    assert len(tr.iterations) == 3
    assert [it["visible"]["failures"][0]["test"] for it in tr.iterations] == ["test_a", "test_b", "test_c"]


def test_converges_after_fix(make_task):
    task = make_task(VIS_ONE, VIS_ONE, [BAD, GOOD])
    tr = run_loop(task, ReplayModel(task.recording))
    assert tr.stop_reason == "visible_tests_pass" and len(tr.iterations) == 2


def test_heldout_never_in_prompts(make_task):
    task = make_task(VIS_ONE, HELD_SECRET, [BAD, "def add(a, b):\n    return 1\n", GOOD])
    m = ReplayModel(task.recording)
    run_loop(task, m, max_iters=5)
    assert len(m.prompts) >= 2
    heldout_src = task.heldout.read_text(encoding="utf-8")
    for p in m.prompts:
        assert "test_secret_heldout_name" not in p
        assert "SECRET_MARKER_XYZ" not in p
        assert "4242" not in p
        assert heldout_src not in p


def test_fix_prompt_contains_failures_and_code(make_task):
    task = make_task(VIS_ONE, HELD_SECRET, [BAD, GOOD])
    m = ReplayModel(task.recording)
    run_loop(task, m)
    first, fix = m.prompts[:2]
    assert "Write add(a, b)." in first and "previous attempt" not in first
    assert BAD in fix
    assert "test_v1" in fix and "v1: expected 3, got 0" in fix
    assert "0/1 passed" in fix
    assert "Write add(a, b)." in fix


def test_build_prompt_first_vs_fix():
    assert "Test failures" not in build_prompt("S", None, None)
    p = build_prompt("S", "CODE", Verdict(1, 2, [{"test": "t", "message": "boom"}]))
    assert "CODE" in p and "- t: boom" in p and "(1/2 passed)" in p


def test_bundled_prompts_do_not_leak_heldout():
    for name in ("roman", "slugify", "duration"):
        task = Task.load(TASKS / name)
        m = ReplayModel(task.attempts("synthetic"))
        run_loop(task, m)
        vis = {l.split("(")[0] for l in task.visible.read_text(encoding="utf-8").splitlines() if l.startswith("def test_")}
        held = [l.split("(")[0] for l in task.heldout.read_text(encoding="utf-8").splitlines() if l.startswith("def test_")]
        for h in held:
            if h in vis:
                continue
            assert all(h[4:] not in p for p in m.prompts), (name, h)


@pytest.mark.parametrize("name,reason,iters,held", [
    ("roman", "visible_tests_pass", None, (5, 5)),
    ("slugify", "visible_tests_pass", None, (2, 5)),
    ("duration", "no_progress", 2, None),
])
def test_bundled_synthetic_tasks(name, reason, iters, held):
    task = Task.load(TASKS / name)
    tr = run_loop(task, ReplayModel(task.attempts("synthetic")))
    assert tr.stop_reason == reason
    if iters is not None:
        assert len(tr.iterations) == iters
    if held is not None:
        assert (tr.final_heldout["passed"], tr.final_heldout["total"]) == held


def test_task_load(make_task):
    task = make_task(VIS_ONE, VIS_ONE, [BAD, GOOD], name="mytask")
    assert task.name == "mytask" and task.recording == [BAD, GOOD]
    assert task.spec == "Write add(a, b)."


def test_trace_to_dict(make_task):
    task = make_task(VIS_ONE, VIS_ONE, [GOOD])
    d = run_loop(task, ReplayModel(task.recording)).to_dict()
    assert d["task"] == "demo" and d["model"] == "replay" and d["iterations"][0]["i"] == 1


LIVE_CELLS = sorted((p.parent.parent.parent.parent.name, p.parent.name)
                    for p in TASKS.glob("*/recordings/live/*/trace.json"))


@pytest.mark.parametrize("name,cell", LIVE_CELLS)
def test_live_recording_replays_to_the_recorded_result(name, cell):
    """Replaying a saved live run must reproduce exactly what the live run reported."""
    task = Task.load(TASKS / name)
    recorded = json.loads((task.folder / "recordings" / "live" / cell / "trace.json").read_text(encoding="utf-8"))
    mode = recorded["info"]["mode"]
    tr = run_loop(task, ReplayModel(task.attempts(f"live/{cell}")), max_iters=recorded["info"]["max_iters"], mode=mode)
    assert tr.stop_reason == recorded["stop_reason"]
    assert tr.final_visible == recorded["final_visible"]
    assert tr.final_heldout == recorded["final_heldout"]
    assert [it["code"] for it in tr.iterations] == [it["code"] for it in recorded["iterations"]]
    heldout_names = [l.split("(")[0][4:] for l in task.heldout.read_text(encoding="utf-8").splitlines()
                     if l.startswith("def test_")]
    visible_src = task.visible.read_text(encoding="utf-8")
    for it in recorded["iterations"]:  # the record keeps the exact prompt and raw reply
        assert it["prompt"] and it["response"]
        assert it["prompt"] == tr.iterations[it["i"] - 1].get("prompt", it["prompt"])
        for h in heldout_names:
            if h not in visible_src:
                assert h not in it["prompt"], (name, cell, h)
        if mode == "blind":
            assert task.spec.strip() not in it["prompt"] and task.interface in it["prompt"]


def test_auto_source_prefers_live(make_task):
    task = make_task(VIS_ONE, HELD_SECRET, [GOOD])
    assert task.source() == "synthetic"
    task.recordings["live/haiku-spec"] = ["LIVE"]
    assert task.attempts() == ["LIVE"] and task.source() == "live/haiku-spec"
    task.recordings["live/sonnet-spec"] = ["S"]
    assert task.source() == "live/sonnet-spec"


def test_blind_prompt_has_interface_not_spec(make_task):
    task = make_task(VIS_ONE, HELD_SECRET, [BAD, GOOD])
    task.interface = "def add(a: int, b: int) -> int"
    m = ReplayModel(task.recording)
    run_loop(task, m, mode="blind")
    assert all("Write add(a, b)." not in p and task.interface in p for p in m.prompts)
    assert "- test_v1:" in m.prompts[1]


def test_blind_without_interface_raises(make_task):
    task = make_task(VIS_ONE, HELD_SECRET, [GOOD])
    task.interface = ""
    with pytest.raises(ValueError):
        run_loop(task, ReplayModel([GOOD]), mode="blind")


def test_bad_mode_raises(make_task):
    task = make_task(VIS_ONE, HELD_SECRET, [GOOD])
    with pytest.raises(ValueError):
        run_loop(task, ReplayModel([GOOD]), mode="nope")


def test_every_bundled_task_has_interface():
    for d in TASKS.iterdir():
        if (d / "spec.md").exists():
            assert (d / "interface.txt").read_text(encoding="utf-8").startswith("def "), d.name
