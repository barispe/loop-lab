"""CLI: python -m loop_lab [--backend replay|claude-cli|api] [--task NAME ...] [--max-iters N] [--out DIR]"""
from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path

from .loop import Task, run_loop, save_live_recording
from .model import AnthropicModel, ClaudeCliModel, ReplayModel
from .report import render

ROOT = Path(__file__).resolve().parent.parent


def _live_infos(tasks_dir: Path, names: list[str]) -> list[dict]:
    out = []
    for n in names:
        f = tasks_dir / n / "recordings" / "live" / "trace.json"
        if f.exists():
            out.append(json.loads(f.read_text(encoding="utf-8"))["info"])
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="loop_lab", description=__doc__)
    ap.add_argument("--tasks-dir", type=Path, default=ROOT / "tasks")
    ap.add_argument("--task", action="append", help="run only these tasks (repeatable)")
    ap.add_argument("--backend", choices=["replay", "claude-cli", "api"], default="replay",
                    help="replay: recorded attempts (free); claude-cli: `claude -p` (your Claude Code login); "
                         "api: Anthropic API (needs ANTHROPIC_API_KEY)")
    ap.add_argument("--live", action="store_true", help="shorthand for --backend api")
    ap.add_argument("--source", choices=["auto", "live", "synthetic"], default="auto",
                    help="replay only: which recordings to use (auto = live if present, else synthetic)")
    ap.add_argument("--model", default=None, help="model alias for claude-cli (default sonnet) or id for api")
    ap.add_argument("--record", action="store_true", help="save live attempts to tasks/<name>/recordings/live/")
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

    try:
        live = {"replay": lambda: None,
                "claude-cli": lambda: ClaudeCliModel(args.model or "sonnet"),
                "api": lambda: AnthropicModel(args.model)}[backend]()
    except RuntimeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    args.out.mkdir(parents=True, exist_ok=True)
    traces, sources = [], set()
    for folder in folders:
        task = Task.load(folder)
        if live:
            model = live
        else:
            attempts = task.attempts(args.source)
            if not attempts:
                print(f"{task.name:<10} skipped: no {args.source} recordings", file=sys.stderr)
                continue
            src = task.source() if args.source == "auto" else args.source
            sources.add(src)
            model = ReplayModel(attempts, name=f"replay:{src}")
        trace = run_loop(task, model, max_iters=args.max_iters)
        if live and args.record:
            save_live_recording(task, trace, {"backend": backend, "model": live.name,
                                              "date": datetime.date.today().isoformat(),
                                              "max_iters": args.max_iters})
        traces.append(trace.to_dict())
        v, h = trace.final_visible, trace.final_heldout
        print(f"{task.name:<10} {len(trace.iterations)} iters  {trace.stop_reason:<20} "
              f"visible {v['passed']}/{v['total']}  held-out {h['passed']}/{h['total']}")
    if not traces:
        print("nothing ran", file=sys.stderr)
        return 2

    if live:
        mode = f"live ({live.name})"
    else:
        mode = "replay of " + " + ".join(sorted(sources)) + " recordings"
        if sources == {"live"}:
            infos = {(i["model"], i["date"]) for i in _live_infos(args.tasks_dir, [t["task"] for t in traces])}
            if len(infos) == 1:
                model_name, date = infos.pop()
                mode = f"live ({model_name}), recorded {date}, replay of live recordings"
    (args.out / "traces.json").write_text(json.dumps(traces, indent=2, ensure_ascii=False), encoding="utf-8")
    (args.out / "report.html").write_text(render(traces, mode), encoding="utf-8")
    print(f"report: {args.out / 'report.html'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
