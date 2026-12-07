"""CLI: python -m loop_lab [--live] [--task NAME ...] [--max-iters N] [--out DIR]"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .loop import Task, run_loop
from .model import AnthropicModel, ReplayModel
from .report import render

ROOT = Path(__file__).resolve().parent.parent


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="loop_lab", description=__doc__)
    ap.add_argument("--tasks-dir", type=Path, default=ROOT / "tasks")
    ap.add_argument("--task", action="append", help="run only these tasks (repeatable)")
    ap.add_argument("--live", action="store_true", help="use the Anthropic API (needs ANTHROPIC_API_KEY)")
    ap.add_argument("--max-iters", type=int, default=5)
    ap.add_argument("--out", type=Path, default=ROOT / "out")
    args = ap.parse_args(argv)

    folders = sorted(p for p in args.tasks_dir.iterdir() if (p / "spec.md").exists())
    if args.task:
        folders = [p for p in folders if p.name in args.task]
    if not folders:
        print("no tasks found", file=sys.stderr)
        return 2

    try:
        live = AnthropicModel() if args.live else None
    except RuntimeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    args.out.mkdir(parents=True, exist_ok=True)
    traces = []
    for folder in folders:
        task = Task.load(folder)
        model = live or ReplayModel(task.recording)
        trace = run_loop(task, model, max_iters=args.max_iters).to_dict()
        traces.append(trace)
        v, h = trace["final_visible"], trace["final_heldout"]
        print(f"{task.name:<10} {len(trace['iterations'])} iters  {trace['stop_reason']:<20} "
              f"visible {v['passed']}/{v['total']}  held-out {h['passed']}/{h['total']}")
    mode = f"live ({live.name})" if live else "replay"
    (args.out / "traces.json").write_text(json.dumps(traces, indent=2, ensure_ascii=False), encoding="utf-8")
    (args.out / "report.html").write_text(render(traces, mode), encoding="utf-8")
    print(f"report: {args.out / 'report.html'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
