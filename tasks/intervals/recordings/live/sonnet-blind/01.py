def merge(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge overlapping (or touching) intervals and return a sorted list."""
    if not intervals:
        return []
    normalized = [(min(a, b), max(a, b)) for a, b in intervals]
    normalized.sort()
    result = []
    cur_start, cur_end = normalized[0]
    for start, end in normalized[1:]:
        if start <= cur_end:
            if end > cur_end:
                cur_end = end
        else:
            result.append((cur_start, cur_end))
            cur_start, cur_end = start, end
    result.append((cur_start, cur_end))
    return result
