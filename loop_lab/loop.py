"""The loop: generate -> verify (visible tests) -> feed failures back -> fix.

The model only ever sees the task description, its last attempt and visible-test failures.
Held-out tests are run by an observer for the report; they never reach the prompt.

Two modes:
  spec  - the model gets the full written spec.
  blind - the model gets only the function signature; it learns the requirements from
          visible-test failures alone (like "make the failing tests pass").
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .model import Model
from .verifier import verify

MODES = ("spec", "blind")

BRIEF = {
    "spec": "## Spec\n{spec}",
    "blind": ("## Interface\n{interface}\n\nThe requirements are not written down. "
              "Infer them from the function name and, later, from test failures."),
}

PROMPT_FIRST = """You are writing a Python module named solution.py.

{brief}

Reply with the full contents of solution.py in one ```python code block."""

PROMPT_FIX = """You are fixing a Python module named solution.py.

{brief}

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
    recordings: dict[str, list[str]]
    folder: Path | None = None
    interface: str = ""

    @classmethod
    def load(cls, folder: Path) -> "Task":
        folder = Path(folder)
        recs = {}
        synth = sorted((folder / "recordings" / "synthetic").glob("*.py"))
        if synth:
            recs["synthetic"] = [p.read_text(encoding="utf-8") for p in synth]
        live = folder / "recordings" / "live"
        for cell in sorted(p for p in live.glob("*") if p.is_dir()) if live.is_dir() else []:
            files = sorted(cell.glob("*.py"))
            if files:
                recs[f"live/{cell.name}"] = [p.read_text(encoding="utf-8") for p in files]
        iface = folder / "interface.txt"
        return cls(folder.name, (folder / "spec.md").read_text(encoding="utf-8"),
                   folder / "visible_tests.py", folder / "heldout_tests.py", recs, folder,
                   iface.read_text(encoding="utf-8").strip() if iface.exists() else "")

    def cells(self) -> list[str]:
        """Recorded live cells, e.g. ['haiku-blind', 'sonnet-spec']."""
        return [k.split("/", 1)[1] for k in self.recordings if k.startswith("live/")]

    def cell_info(self, cell: str) -> dict:
        data = json.loads((self.folder / "recordings" / "live" / cell / "trace.json").read_text(encoding="utf-8"))
        return data["info"]

    def attempts(self, source: str = "auto") -> list[str]:
        """'synthetic', 'live/<cell>', or 'auto' (first live cell, else synthetic)."""
        if source == "auto":
            source = self.source()
        return self.recordings.get(source, [])

    @property
    def recording(self) -> list[str]:
        return self.attempts("auto")

    def source(self) -> str:
        live = sorted(k for k in self.recordings if k.startswith("live/"))
        if "live/sonnet-spec" in live:
            return "live/sonnet-spec"
        if live:
            return live[0]
        return "synthetic" if "synthetic" in self.recordings else "none"


@dataclass
class Trace:
    task: str
    model: str
    mode: str = "spec"
    iterations: list[dict] = field(default_factory=list)
    stop_reason: str = ""
    final_visible: dict | None = None
    final_heldout: dict | None = None

    def to_dict(self) -> dict:
        return self.__dict__.copy()


def build_prompt(spec: str, code: str | None, verdict, mode: str = "spec", interface: str = "") -> str:
    brief = BRIEF[mode].format(spec=spec, interface=interface)
    if code is None:
        return PROMPT_FIRST.format(brief=brief)
    failures = "\n".join(f"- {f['test']}: {f['message']}" for f in verdict.failures)
    return PROMPT_FIX.format(brief=brief, code=code, passed=verdict.passed, total=verdict.total, failures=failures)


def run_loop(task: Task, model: Model, max_iters: int = 5, timeout: float = 10.0, mode: str = "spec") -> Trace:
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    if mode == "blind" and not task.interface:
        raise ValueError(f"task {task.name} has no interface.txt, needed for blind mode")
    trace = Trace(task.name, model.name, mode)
    code, verdict, last_sig = None, None, None
    for i in range(1, max_iters + 1):
        prompt = build_prompt(task.spec, code, verdict, mode, task.interface)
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


def save_live_recording(task: Task, trace: Trace, info: dict, cell: str) -> Path:
    """Write a live run to tasks/<name>/recordings/live/<cell>/: one NN.py per attempt plus trace.json."""
    out = task.folder / "recordings" / "live" / cell
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.py"):
        old.unlink()
    for it in trace.iterations:
        (out / f"{it['i']:02d}.py").write_text(it["code"], encoding="utf-8")
    (out / "trace.json").write_text(json.dumps({"info": info, **trace.to_dict()}, indent=2, ensure_ascii=False),
                                    encoding="utf-8")
    return out
