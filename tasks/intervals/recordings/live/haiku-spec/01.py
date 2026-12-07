def merge(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge closed integer intervals that overlap or touch.

    Intervals may be given in any order. Intervals that share an endpoint
    or overlap are combined; intervals separated by at least one integer
    gap are kept apart. The input list is not modified.

    Raises:
        ValueError: if any interval has start > end.
    """
    for start, end in intervals:
        if start > end:
            raise ValueError(f"invalid interval ({start}, {end}): start > end")

    if not intervals:
        return []

    ordered = sorted(intervals)
    merged: list[tuple[int, int]] = []
    cur_start, cur_end = ordered[0]

    for start, end in ordered[1:]:
        if start <= cur_end:
            if end > cur_end:
                cur_end = end
        else:
            merged.append((cur_start, cur_end))
            cur_start, cur_end = start, end

    merged.append((cur_start, cur_end))
    return merged
