Write `merge(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]` that merges closed integer
intervals `(start, end)`.

- Input may be in any order; output is sorted by start and contains no overlapping intervals.
- Intervals that overlap OR touch (one ends exactly where the next starts, e.g. `(1, 3)` and `(3, 5)`)
  are merged. Intervals with a gap, even of one integer (`(1, 2)` and `(3, 4)`), are NOT merged.
- Single-point intervals like `(4, 4)` are valid. Negative numbers are valid.
- Return a new list of tuples; do not modify the input list.
- Raise `ValueError` if any interval has start > end. An empty input returns `[]`.
