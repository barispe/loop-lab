# Loop Lab

A small, verifier-first **generate → verify → fix** agent loop, written by a QA engineer.

Instead of prompting a model once and eyeballing the answer, Loop Lab runs a loop:

1. the model writes `solution.py` from a short spec,
2. a **verifier** runs the visible tests in a separate process with a timeout,
3. the failure messages go back to the model, and it tries again,
4. the loop stops when the visible tests pass, when the same tests fail twice in a row (no progress), or when the iteration budget is used up.

The QA twist is **held-out tests**. Each task also has tests the model never sees. They run only as an observer, so the report can show
whether "all tests pass" actually means the fix generalised, or whether the loop just patched its way past the feedback.

![Loop Lab report](docs/report.png)

## Run it (free, no API key)

```bash
python -m loop_lab            # replay mode: recorded attempts, deterministic
# open out/report.html
```

Output:

```
duration   2 iters  no_progress          visible 4/6  held-out 3/3
roman      3 iters  visible_tests_pass   visible 7/7  held-out 5/5
slugify    3 iters  visible_tests_pass   visible 5/5  held-out 2/5
```

The three bundled tasks each show a different loop outcome:

| Task | What happens | Why it matters |
|---|---|---|
| `roman` | converges in 3 iterations, held-out tests agree | the happy path |
| `slugify` | passes every visible test by special-casing the letters in the feedback (`ç ş ı`), fails 3/5 held-out tests (`İ ğ ü é`, symbol-only input) | "done" is a claim, not a proof: overfitting to the verifier |
| `duration` | repeats the same two failures, loop stops after 2 iterations | stop rule that saves budget and hands off to a human |

**Replay mode is honest about what it is:** the attempts in `tasks/*/recording/` are hand-written, representative model outputs, not captured live runs.
They exist so the demo is free and reproducible.

## Live mode (optional)

```bash
export ANTHROPIC_API_KEY=...        # read from the environment only, never written to disk
python -m loop_lab --live            # model: $LOOPLAB_MODEL, default claude-sonnet-5-5
python -m loop_lab --live --task slugify --max-iters 4
```

No SDK needed (plain `urllib`). Each iteration is one API call.

## Add a task

```
tasks/<name>/
  spec.md            # what to build; this is all the model gets on the first turn
  visible_tests.py   # failures are fed back to the model
  heldout_tests.py   # never shown; observer only
  recording/01.py…   # attempts for replay mode
```

Tests are plain functions using `eq(actual, expected, label)` and `raises(Exc, fn, *args, label=...)` from the bundled harness.

## Design notes

- **The maker never sees the checker.** Prompts contain the spec, the previous attempt and visible-test failures only. A test checks that held-out test names never reach a prompt.
- **Isolation.** Each verification copies the candidate code into a fresh temp directory and runs it in a subprocess with a timeout (infinite loops become a `<timeout>` failure). This is process isolation, not a security sandbox: only run live mode on tasks you trust.
- **Stop rules are part of the design**, not an afterthought: success, no progress (same failing set twice), iteration budget.
- **Stdlib only.** `pytest` is needed only to run the project's own tests.

## Development

```bash
python -m pip install pytest
python -m pytest -q
```

## Background

Loop Lab borrows the core of Karpathy's [autoresearch](https://github.com/karpathy/autoresearch) loop (change, measure with a fixed verifier, keep or discard, repeat) and the
"keep the maker away from the checker" rule from Addy Osmani's [Loop Engineering](https://addyosmani.com/blog/loop-engineering).
