"""Loop Lab CLI.

  python -m loop_lab                                   matrix report from all recorded live runs
  python -m loop_lab --source synthetic                card report for the synthetic examples
  python -m loop_lab --source live/sonnet-spec         card report for one recorded cell
  python -m loop_lab --backend claude-cli --model haiku --mode blind --record   new live run
"""
from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path

from .loop import MODES, Task, run_loop, save_live_recording
from .model import AnthropicModel, ClaudeCliModel, ReplayModel
from .report import render, render_matrix

ROOT = Path(__file__).resolve().parent.parent


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="loop_lab", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tasks-dir", type=Path, default=ROOT / "tasks")
    ap.add_argument("--task", action="append", help="run only these tasks (repeatable)")
    ap.add_argument("--backend", choices=["replay", "claude-cli", "api"], default="replay",
                    help="replay: recorded attempts (free); claude-cli: `claude -p` (your Claude Code login); "
                         "api: Anthropic API (needs ANTHROPIC_API_KEY)")
    ap.add_argument("--live", action="store_true", help="shorthand for --backend api")
    ap.add_argument("--source", default="matrix",
                    help="replay only: 'matrix' (all live cells), 'synthetic', 'auto' or 'live/<cell>'")
    ap.add_argument("--mode", choices=MODES, default="spec", help="live runs: spec or blind")
    ap.add_argument("--model", default=None, help="model alias for claude-cli (default sonnet) or id for api")
    ap.add_argument("--record", action="store_true",
                    help="save live attempts to tasks/<name>/recordings/live/<model>-<mode>/")
    ap.add_argument("--max-iters", type=int, default=5)
    ap.add_argument("--out", type=Path, default=ROOT / "out")
    args = ap.parse_args(argv)
    backend = "api" if args.live else args.backend

    folders = sorted(p for p in args.tasks_dir.iterdir() if (p / "spec.md").exists())
    if args.task:
        folders = [p for p in folders if p.name in args.task]
    if not folders:
        print("no tasks found", file=sys.stderr)
        return 2
    args.out.mkdir(parents=True, exist_ok=True)

    if backend == "replay" and args.source == "matrix":
        return _matrix(folders, args.out)

    try:
        live = {"replay": lambda: None,
                "claude-cli": lambda: ClaudeCliModel(args.model or "sonnet"),
                "api": lambda: AnthropicModel(args.model)}[backend]()
    except RuntimeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    traces, sources = [], set()
    for folder in folders:
        task = Task.load(folder)
        mode = args.mode
        if live:
            model = live
        else:
            src = task.source() if args.source == "auto" else args.source
            attempts = task.attempts(src)
            if not attempts:
                print(f"{task.name:<10} skipped: no {src} recordings", file=sys.stderr)
                continue
            sources.add(src)
            if src.startswith("live/"):
                mode = task.cell_info(src.split("/", 1)[1]).get("mode", "spec")
            model = ReplayModel(attempts, name=f"replay:{src}")
        trace = run_loop(task, model, max_iters=args.max_iters, mode=mode)
        if live and args.record:
            alias = (args.model or "sonnet").split("-")[1] if (args.model or "").startswith("claude-") else (args.model or "sonnet")
            cell = f"{alias}-{mode}"
            save_live_recording(task, trace, {"backend": backend, "model": live.name, "mode": mode, "cell": cell,
                                              "date": datetime.date.today().isoformat(),
                                              "max_iters": args.max_iters}, cell)
        traces.append(trace.to_dict())
        _print_line(task.name, trace.to_dict())
    if not traces:
        print("nothing ran", file=sys.stderr)
        return 2

    if live:
        mode_label = f"live ({live.name}, {args.mode})"
    else:
        mode_label = "replay of " + " + ".join(sorted(sources)) + " recordings"
    _write(args.out, traces, render(traces, mode_label))
    return 0


def _matrix(folders: list[Path], out: Path) -> int:
    results: dict[str, dict[str, dict]] = {}
    flat = []
    for folder in folders:
        task = Task.load(folder)
        for cell in task.cells():
            info = task.cell_info(cell)
            trace = run_loop(task, ReplayModel(task.attempts(f"live/{cell}"), name=info["model"]),
                             max_iters=info["max_iters"], mode=info.get("mode", "spec")).to_dict()
            trace["cell"] = cell
            results.setdefault(task.name, {})[cell] = trace
            flat.append(trace)
            _print_line(f"{task.name} [{cell}]", trace)
    if not flat:
        print("no live recordings found; try --source synthetic", file=sys.stderr)
        return 2
    dates = sorted({Task.load(f).cell_info(c)["date"] for f in folders for c in Task.load(f).cells()})
    note = (f"Replayed from recorded live runs ({', '.join(dates)}); prompts, replies and attempts are in "
            f"tasks/<name>/recordings/live/<cell>/.")
    _write(out, flat, render_matrix(results, note))
    return 0


def _print_line(label: str, t: dict) -> None:
    v, h = t["final_visible"], t["final_heldout"]
    print(f"{label:<26} {len(t['iterations'])} iters  {t['stop_reason']:<20} "
          f"visible {v['passed']}/{v['total']}  held-out {h['passed']}/{h['total']}")


def _write(out: Path, traces: list[dict], page: str) -> None:
    (out / "traces.json").write_text(json.dumps(traces, indent=2, ensure_ascii=False), encoding="utf-8")
    (out / "report.html").write_text(page, encoding="utf-8")
    print(f"report: {out / 'report.html'}")


if __name__ == "__main__":
    raise SystemExit(main())
