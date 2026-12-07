import textwrap
from pathlib import Path

import pytest

from loop_lab.loop import Task

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "tasks"

GOOD = "def add(a, b):\n    return a + b\n"


def write_tests(path: Path, body: str) -> Path:
    path.write_text("from _harness import eq, raises\nfrom solution import add\n\n" + textwrap.dedent(body), encoding="utf-8")
    return path


@pytest.fixture
def tf(tmp_path):
    def make(body, name="t.py"):
        return write_tests(tmp_path / name, body)
    return make


@pytest.fixture
def make_task(tmp_path):
    def make(visible, heldout, attempts, name="demo"):
        d = tmp_path / name
        (d / "recordings" / "synthetic").mkdir(parents=True)
        (d / "spec.md").write_text("Write add(a, b).", encoding="utf-8")
        write_tests(d / "visible_tests.py", visible)
        write_tests(d / "heldout_tests.py", heldout)
        for i, a in enumerate(attempts, 1):
            (d / "recordings" / "synthetic" / f"{i:02d}.py").write_text(a, encoding="utf-8")
        return Task.load(d)
    return make
