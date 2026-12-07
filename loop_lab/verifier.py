"""Run a test file against candidate code in an isolated temp dir and subprocess."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

HARNESS = Path(__file__).with_name("_harness.py")


@dataclass
class Verdict:
    passed: int
    total: int
    failures: list[dict] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.total > 0 and self.passed == self.total

    @property
    def rate(self) -> float:
        return self.passed / self.total if self.total else 0.0

    def signature(self) -> tuple[str, ...]:
        """What failed, ignoring message details. Used to detect a loop that stopped making progress."""
        return tuple(sorted(f["test"] for f in self.failures))

    def to_dict(self) -> dict:
        return {"passed": self.passed, "total": self.total, "failures": self.failures}


def count_tests(test_file: Path) -> int:
    return sum(1 for line in test_file.read_text(encoding="utf-8").splitlines() if line.startswith("def test_"))


def verify(code: str, test_file: Path, timeout: float = 10.0) -> Verdict:
    test_file = Path(test_file)
    total = count_tests(test_file)
    with tempfile.TemporaryDirectory(prefix="looplab_") as tmp:
        tmp_path = Path(tmp)
        (tmp_path / "solution.py").write_text(code, encoding="utf-8")
        shutil.copy(HARNESS, tmp_path / "_harness.py")
        shutil.copy(test_file, tmp_path / "tests_under_run.py")
        try:
            proc = subprocess.run(
                [sys.executable, "_harness.py", "tests_under_run.py"],
                cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", errors="replace",
                timeout=timeout, env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            )
        except subprocess.TimeoutExpired:
            return Verdict(0, total, [{"test": "<timeout>", "message": f"no result within {timeout}s"}])
    lines = [l for l in proc.stdout.strip().splitlines() if l.startswith("{")]
    if not lines:
        err = (proc.stderr.strip().splitlines() or ["no output"])[-1]
        return Verdict(0, total, [{"test": "<crash>", "message": err}])
    data = json.loads(lines[-1])
    if data["total"] == 0:  # import failed: count every test as failed
        return Verdict(0, total, data["failures"])
    return Verdict(data["passed"], data["total"], data["failures"])
