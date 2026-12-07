def _literal_pred(ch):
    def pred(c):
        return c == ch
    return pred


def _any_pred():
    def pred(c):
        return True
    return pred


def _class_pred(ranges, negated):
    def pred(c):
        hit = False
        for lo, hi in ranges:
            if lo <= c <= hi:
                hit = True
                break
        return hit != negated
    return pred


def _read_class_char(pattern, p):
    """Read one (possibly escaped) character inside a class starting at p."""
    if pattern[p] == "\\":
        if p + 1 >= len(pattern):
            raise ValueError("trailing lone backslash in pattern")
        return pattern[p + 1], p + 2
    return pattern[p], p + 1


def _parse_class(pattern, i):
    """Parse a class whose '[' is at index i. Returns (pred, next_index)."""
    n = len(pattern)
    j = i + 1
    negated = False
    if j < n and pattern[j] == "^":
        negated = True
        j += 1

    ranges = []
    closed = False
    while j < n:
        if pattern[j] == "]":
            closed = True
            j += 1
            break
        lo, j = _read_class_char(pattern, j)
        # Range: lo-hi, where '-' is followed by a char that is not the closing ']'
        if j < n and pattern[j] == "-" and j + 1 < n and pattern[j + 1] != "]":
            hi, j = _read_class_char(pattern, j + 1)
            if hi < lo:
                raise ValueError("invalid character range in class")
            ranges.append((lo, hi))
        else:
            ranges.append((lo, lo))

    if not closed:
        raise ValueError("unterminated character class")
    return _class_pred(ranges, negated), j


def _parse(pattern):
    """Turn pattern into a list of [predicate, min_count, max_count_or_None, quantified]."""
    atoms = []
    n = len(pattern)
    i = 0
    while i < n:
        c = pattern[i]
        if c == "\\":
            if i + 1 >= n:
                raise ValueError("trailing lone backslash in pattern")
            atoms.append([_literal_pred(pattern[i + 1]), 1, 1, False])
            i += 2
        elif c == "[":
            pred, i = _parse_class(pattern, i)
            atoms.append([pred, 1, 1, False])
        elif c == ".":
            atoms.append([_any_pred(), 1, 1, False])
            i += 1
        elif c in "*+?":
            if not atoms or atoms[-1][3]:
                raise ValueError("quantifier '%s' has nothing to apply to" % c)
            last = atoms[-1]
            if c == "*":
                last[1], last[2] = 0, None
            elif c == "+":
                last[1], last[2] = 1, None
            else:
                last[1], last[2] = 0, 1
            last[3] = True
            i += 1
        else:
            atoms.append([_literal_pred(c), 1, 1, False])
            i += 1
    return atoms


def match(pattern: str, text: str) -> bool:
    atoms = _parse(pattern)
    m = len(text)
    n = len(atoms)

    # nxt[j] == True means atoms[idx+1:] can match text[j:] entirely.
    nxt = [j == m for j in range(m + 1)]
    for idx in range(n - 1, -1, -1):
        pred, lo, hi, _ = atoms[idx]
        cur = [False] * (m + 1)
        for j in range(m + 1):
            # Longest run of consecutive characters from j satisfying this atom.
            run = 0
            while j + run < m and (hi is None or run < hi) and pred(text[j + run]):
                run += 1
            for k in range(lo, run + 1):
                if nxt[j + k]:
                    cur[j] = True
                    break
        nxt = cur
    return nxt[0]
