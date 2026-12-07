"""The loop: generate -> verify (visible tests) -> feed failures back -> fix.

The model only ever sees the spec, its last attempt and visible-test failures.
Held-out tests are run by an observer for the report; they never reach the prompt.
"""
from __future__ import annotations

import json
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


SOURCES = ("live", "synthetic")


@dataclass
class Task:
    name: str
    spec: str
    visible: Path
    heldout: Path
    recordings: dict[str, list[str]]
    folder: Path | None = None

    @classmethod
    def load(cls, folder: Path) -> "Task":
        folder = Path(folder)
        recs = {}
        for src in SOURCES:
            files = sorted((folder / "recordings" / src).glob("*.py"))
            if files:
                recs[src] = [p.read_text(encoding="utf-8") for p in files]
        return cls(folder.name, (folder / "spec.md").read_text(encoding="utf-8"),
                   folder / "visible_tests.py", folder / "heldout_tests.py", recs, folder)

    def attempts(self, source: str = "auto") -> list[str]:
        """Recorded attempts for replay. 'auto' prefers real live recordings over synthetic ones."""
        if source == "auto":
            source = next((s for s in SOURCES if s in self.recordings), "live")
        return self.recordings.get(source, [])

    @property
    def recording(self) -> list[str]:
        return self.attempts("auto")

    def source(self) -> str:
        return next((s for s in SOURCES if s in self.recordings), "none")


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
        prompt = build_prompt(task.spec, code, verdict)
        code = model.generate(prompt)
        verdict = verify(code, task.visible, timeout)
        observed = verify(code, task.heldout, timeout)  # observer only, never fed back
        it = {"i": i, "code": code, "visible": verdict.to_dict(), "heldout": observed.to_dict()}
        meta = getattr(model, "last_meta", None)
        if meta:  # live backends: keep the exact prompt, raw reply and usage for the record
            it.update(prompt=prompt, **meta)
        trace.iterations.append(it)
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


def save_live_recording(task: Task, trace: Trace, info: dict) -> Path:
    """Write a live run to tasks/<name>/recordings/live/: one NN.py per attempt plus trace.json."""
    out = task.folder / "recordings" / "live"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.py"):
        old.unlink()
    for it in trace.iterations:
        (out / f"{it['i']:02d}.py").write_text(it["code"], encoding="utf-8")
    (out / "trace.json").write_text(json.dumps({"info": info, **trace.to_dict()}, indent=2, ensure_ascii=False),
                                    encoding="utf-8")
    return out
