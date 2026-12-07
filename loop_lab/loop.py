"""The loop: generate -> verify (visible tests) -> feed failures back -> fix.

The model only ever sees the spec, its last attempt and visible-test failures.
Held-out tests are run by an observer for the report; they never reach the prompt.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .model import Model
from .verifier import verify

PROMPT_FIRST = """You are writing a Python module named solution.py.

## Spec
{spec}

Reply with the full contents of solution.py in one ```python code block."""

PROMPT_FIX = """You are fixing a Python module named solution.py.

## Spec
{spec}

## Your previous attempt
```python
{code}
```

## Test failures ({passed}/{total} passed)
{failures}

Reply with the full corrected solution.py in one ```python code block."""


@dataclass
class Task:
    name: str
    spec: str
    visible: Path
    heldout: Path
    recording: list[str]

    @classmethod
    def load(cls, folder: Path) -> "Task":
        folder = Path(folder)
        attempts = [p.read_text(encoding="utf-8") for p in sorted((folder / "recording").glob("*.py"))]
        return cls(folder.name, (folder / "spec.md").read_text(encoding="utf-8"),
                   folder / "visible_tests.py", folder / "heldout_tests.py", attempts)


@dataclass
class Trace:
    task: str
    model: str
    iterations: list[dict] = field(default_factory=list)
    stop_reason: str = ""
    final_visible: dict | None = None
    final_heldout: dict | None = None

    def to_dict(self) -> dict:
        return self.__dict__.copy()


def build_prompt(spec: str, code: str | None, verdict) -> str:
    if code is None:
        return PROMPT_FIRST.format(spec=spec)
    failures = "\n".join(f"- {f['test']}: {f['message']}" for f in verdict.failures)
    return PROMPT_FIX.format(spec=spec, code=code, passed=verdict.passed, total=verdict.total, failures=failures)


def run_loop(task: Task, model: Model, max_iters: int = 5, timeout: float = 10.0) -> Trace:
    trace = Trace(task.name, model.name)
    code, verdict, last_sig = None, None, None
    for i in range(1, max_iters + 1):
        code = model.generate(build_prompt(task.spec, code, verdict))
        verdict = verify(code, task.visible, timeout)
        observed = verify(code, task.heldout, timeout)  # observer only, never fed back
        trace.iterations.append({"i": i, "code": code, "visible": verdict.to_dict(), "heldout": observed.to_dict()})
        if verdict.ok:
            trace.stop_reason = "visible_tests_pass"
            break
        sig = verdict.signature()
        if sig == last_sig:
            trace.stop_reason = "no_progress"
            break
        last_sig = sig
    else:
        trace.stop_reason = "max_iters"
    trace.final_visible = trace.iterations[-1]["visible"]
    trace.final_heldout = trace.iterations[-1]["heldout"]
    return trace
