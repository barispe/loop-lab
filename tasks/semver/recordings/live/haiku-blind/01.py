def compare(a: str, b: str) -> int:
    """Compare two strings lexicographically.

    Returns -1 if a sorts before b, 0 if they are equal, and 1 if a sorts after b.
    The comparison is case-sensitive and uses Unicode code point order.
    """
    if a < b:
        return -1
    if a > b:
        return 1
    return 0
