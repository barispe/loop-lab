# Loop Lab

A small, verifier-first **generate → verify → fix** agent loop, written by a QA engineer.

Instead of prompting a model once and eyeballing the answer, Loop Lab runs a loop:

1. the model writes `solution.py` from a short spec,
2. a **verifier** runs the visible tests in a separate process with a timeout,
3. the failure messages go back to the model, and it tries again,
4. the loop stops when the visible tests pass, when the same tests fail twice in a row (no progress), or when the iteration budget is used up.

The QA twist is **held-out tests**. Each task also has tests the model never sees: they run only as an observer, so the report can show
whether "all visible tests pass" actually means the code is right, or whether the loop just satisfied the feedback.

## Experiment: when does the loop earn its keep? (live runs, 7 Dec 2026)

![Experiment matrix](docs/report-matrix.png)

Nine tasks, two models (Claude Haiku and Sonnet via Claude Code), two modes, one run per cell, at most 5 iterations:

- **spec**: the model reads the full written spec.
- **blind**: the model gets only the function signature and learns the requirements from visible-test failures, the way a "make the failing tests pass" loop works.

The visible tests are deliberately thin (3 per task for the six newer tasks). The held-out tests cover what the spec says, and were checked against independent reference solutions before any run.
To save quota, sonnet blind ran only on the five tasks where haiku blind missed held-out tests. The sonnet spec column is the earlier run of the first six tasks.

**Findings, as they came out:**

- **With the written spec, 15 of 15 runs passed every held-out test, all on the first attempt.** Haiku solved even the hard tasks (regex subset, semver precedence, interval merging) with no feedback round.
- **Blind, 14 of 14 runs reported "all visible tests pass", but only 4 passed every held-out test.** The 10 gaps ranged from 1 to 11 missed held-out cases.
- **A stronger model did not close the gap.** On the same five tasks, sonnet blind scored about the same as haiku blind: 0 of 5 fully passed, 69% → 72% mean held-out score. Most misses were requirements the thin tests never pinned down (e.g. rejecting `03/05/2024`, semver validation rules), and no model can infer those from a passing suite.
- **The loop did its narrow job.** 5 runs failed visible tests on the first attempt and were fixed after feedback, all within 2 iterations, and no run stalled. But fixing visible failures never turned an incomplete solution into a complete one: the number of tasks passing every held-out test did not go up in any column.

The QA takeaway: a generate → verify → fix loop is only as good as its verifier. "Green" from a thin test suite was a false signal in 10 of 14 blind runs; the spec, or a held-out suite, is what catches it.

Every prompt, raw reply, token count and attempt is saved in `tasks/<name>/recordings/live/<model>-<mode>/` (`NN.py` + `trace.json`). A test replays each cell and checks that it reproduces the recorded result exactly.

## Synthetic examples: what the loop does when things go wrong

The live runs never stalled, so three tasks also ship **synthetic** recordings: hand-written attempts, clearly labelled, not model output.
They exist to demonstrate (and test) the loop's mechanics:

![Synthetic report](docs/report-synthetic.png)

- `roman`: converges in 3 iterations, the happy path of feedback → fix.
- `slugify`: passes every visible test by special-casing only the letters named in the feedback, fails 3/5 held-out tests. This is what overfitting to the verifier looks like.
- `duration`: the same two tests fail twice, so the loop stops itself and hands off to a human.

## Run it

```bash
python -m loop_lab                              # experiment matrix from the recorded live runs (free, deterministic)
python -m loop_lab --source live/haiku-blind    # card view of one recorded cell
python -m loop_lab --source synthetic           # replay the synthetic failure-path examples
# then open out/report.html
```

### Backends for new live runs

```bash
# Claude Code headless (`claude -p`): uses your existing Claude Code login, no API key
python -m loop_lab --backend claude-cli --model haiku --mode blind --max-iters 5 --record

# Anthropic API: key read from the environment only, never written to disk
export ANTHROPIC_API_KEY=...
python -m loop_lab --backend api --model claude-sonnet-5-5
```

The `claude-cli` backend calls `claude -p --output-format json --tools "" --no-session-persistence --strict-mcp-config` with a one-line system prompt
from an empty temp directory, so the model sees only the loop's prompt: no tools, no project files. `--record` writes (and overwrites) `tasks/<name>/recordings/live/<model>-<mode>/`.

## Add a task

```
tasks/<name>/
  spec.md                 # the full requirements (spec mode)
  interface.txt           # the function signature only (blind mode)
  visible_tests.py        # failures are fed back to the model
  heldout_tests.py        # never shown; observer only
  recordings/live/<cell>/ # written by --record, e.g. haiku-blind/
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
