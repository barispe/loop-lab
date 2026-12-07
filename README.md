# Loop Lab

A small, verifier-first **generate → verify → fix** agent loop, written by a QA engineer.

Instead of prompting a model once and eyeballing the answer, Loop Lab runs a loop:

1. the model writes `solution.py` from a short spec,
2. a **verifier** runs the visible tests in a separate process with a timeout,
3. the failure messages go back to the model, and it tries again,
4. the loop stops when the visible tests pass, when the same tests fail twice in a row (no progress), or when the iteration budget is used up.

The QA twist is **held-out tests**. Each task also has tests the model never sees: they run only as an observer, so the report can show
whether "all visible tests pass" actually means the code is right, or whether the loop just satisfied the feedback.

## Live result (Claude Sonnet via Claude Code, 7 Dec 2026)

![Live run report](docs/report-live.png)

Six tasks, one run each, at most 5 iterations. The visible tests are deliberately thin (3 tests for the three new tasks); the held-out tests cover the edge cases the spec describes.

| Task | Visible | Held-out | Iterations |
|---|---|---|---|
| `calc`, expression evaluator without `eval` | 3/3 | 13/13 | 1 |
| `csv_row`, RFC 4180 line parser without `csv` | 3/3 | 9/9 | 1 |
| `dates`, multi-format date parser with leap-year rules | 3/3 | 13/13 | 1 |
| `duration`, `"1h 30m"` → seconds | 6/6 | 3/3 | 1 |
| `roman`, integer → Roman numeral | 7/7 | 5/5 | 1 |
| `slugify`, URL slugs with Turkish letters | 5/5 | 5/5 | 1 |

**What this shows, as it is:** with a complete written spec, Sonnet solved every task on the first attempt, so the fix loop never had to run and
**no overfitting appeared**. The held-out tests are what let us say that with some confidence rather than trusting "3/3 visible". The tests themselves were checked against independent reference solutions before the run.
The visible-only score would have looked identical for a solution that skipped leap years or escaped quotes; the held-out set is what tells them apart.

Every prompt, raw reply, token count and attempt is saved in `tasks/<name>/recordings/live/` (`NN.py` + `trace.json`), and a test checks that
replaying them reproduces the recorded result exactly.

## Synthetic examples: what the loop does when things go wrong

The live run did not exercise the failure paths, so three tasks also ship **synthetic** recordings: hand-written attempts, clearly labelled, not model output.
They exist to demonstrate (and test) the loop's mechanics:

![Synthetic report](docs/report-synthetic.png)

- `roman`: converges in 3 iterations, the happy path of feedback → fix.
- `slugify`: passes every visible test by special-casing only the letters named in the feedback, fails 3/5 held-out tests. This is what overfitting to the verifier looks like.
- `duration`: the same two tests fail twice, so the loop stops itself and hands off to a human.

## Run it

```bash
python -m loop_lab                          # replay the recorded live run (free, deterministic)
python -m loop_lab --source synthetic       # replay the synthetic failure-path examples
# then open out/report.html
```

### Backends for new live runs

```bash
# Claude Code headless (`claude -p`): uses your existing Claude Code login, no API key
python -m loop_lab --backend claude-cli --model sonnet --max-iters 5 --record

# Anthropic API: key read from the environment only, never written to disk
export ANTHROPIC_API_KEY=...
python -m loop_lab --backend api --model claude-sonnet-5-5
```

The `claude-cli` backend calls `claude -p --output-format json --tools "" --no-session-persistence --strict-mcp-config` with a one-line system prompt
from an empty temp directory, so the model sees only the loop's prompt: no tools, no project files. `--record` overwrites `tasks/<name>/recordings/live/`.

## Add a task

```
tasks/<name>/
  spec.md                 # the full requirements; all the model gets on the first turn
  visible_tests.py        # failures are fed back to the model
  heldout_tests.py        # never shown; observer only
  recordings/live/        # written by --record
  recordings/synthetic/   # optional hand-written attempts (01.py, 02.py, …)
```

Tests are plain functions using `eq(actual, expected, label)` and `raises(Exc, fn, *args, label=...)` from the bundled harness.

## Design notes

- **The maker never sees the checker.** Prompts contain the spec, the previous attempt and visible-test failures only. Tests check that held-out test names never reach a prompt.
- **Isolation.** Each verification copies the candidate code into a fresh temp directory and runs it in a subprocess with a timeout (infinite loops become a `<timeout>` failure). This is process isolation, not a security sandbox: only run live backends on tasks you trust.
- **Stop rules are part of the design:** success, no progress (same failing set twice), iteration budget.
- **Stdlib only.** `pytest` is needed only for the project's own tests.

## Development

```bash
python -m pip install pytest
python -m pytest -q
```

## Background

Loop Lab borrows the core of Karpathy's [autoresearch](https://github.com/karpathy/autoresearch) loop (change, measure with a fixed verifier, keep or discard, repeat) and the
"keep the maker away from the checker" rule from Addy Osmani's [Loop Engineering](https://addyosmani.com/blog/loop-engineering).

## License

MIT © 2026 Barış P.
