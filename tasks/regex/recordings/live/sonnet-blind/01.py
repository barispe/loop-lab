def match(pattern: str, text: str) -> bool:
    """Wildcard matching: '?' matches any single character,
    '*' matches any sequence (including empty). Whole-string match."""
    p, t = 0, 0
    star = -1
    mark = 0
    while t < len(text):
        if p < len(pattern) and pattern[p] == '*':
            star = p
            mark = t
            p += 1
        elif p < len(pattern) and (pattern[p] == '?' or pattern[p] == text[t]):
            p += 1
            t += 1
        elif star != -1:
            p = star + 1
            mark += 1
            t = mark
        else:
            return False
    while p < len(pattern) and pattern[p] == '*':
        p += 1
    return p == len(pattern)
