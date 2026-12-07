def merge(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge overlapping and touching intervals.

    Intervals are (start, end) pairs. Two intervals are merged when they
    overlap or touch (i.e. the next start is <= the current end). The input
    is not modified, and the result is sorted by start with no overlaps.

    Examples:
        merge([(1, 3), (2, 6), (8, 10)]) -> [(1, 6), (8, 10)]
        merge([(1, 4), (4, 5)])          -> [(1, 5)]
        merge([])                        -> []
    """
    if not intervals:
        return []

    ordered = sorted(intervals, key=lambda iv: (iv[0], iv[1]))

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
