def match(pattern: str, text: str) -> bool:
    """
    Return True if `pattern` matches the entire `text`.

    Supported syntax:
      - '.'       matches any single character.
      - '[...]'   matches one character from the set. Ranges such as 'a-c'
                  are supported, and a leading '^' negates the set. A ']'
                  immediately after '[' or '[^' is a literal. An unclosed
                  '[' is treated as a literal '['.
      - 'x*'      matches zero or more occurrences of the preceding element
                  x, where x may be a literal, '.', or a character class.
      - Any other character matches itself literally.

    A '*' with no preceding element is treated as a literal '*'.
    """

    def parse_class(start):
        """Parse a character class beginning at pattern[start] == '['.
        Returns (predicate, next_index), or None if the class is unclosed."""
        n = len(pattern)
        j = start + 1
        negate = False
        if j < n and pattern[j] == '^':
            negate = True
            j += 1
        ranges = []
        first = True
        while j < n:
            c = pattern[j]
            if c == ']' and not first:
                def pred(ch, ranges=ranges, negate=negate):
                    inside = any(lo <= ch <= hi for lo, hi in ranges)
                    return inside != negate
                return pred, j + 1
            first = False
            if j + 2 < n and pattern[j + 1] == '-' and pattern[j + 2] != ']':
                ranges.append((c, pattern[j + 2]))
                j += 3
            else:
                ranges.append((c, c))
                j += 1
        return None  # unclosed class

    def literal_pred(lit):
        return lambda ch, lit=lit: ch == lit

    def any_pred(ch):
        return True

    # Tokenize the pattern into (predicate, star) pairs.
    tokens = []
    i = 0
    n = len(pattern)
    while i < n:
        ch = pattern[i]

        if ch == '*':
            if tokens and tokens[-1][1]:
                # Redundant '*' after an already-starred element: skip.
                i += 1
                continue
            # Leading '*' with nothing to repeat: literal '*' (never starred).
            tokens.append((literal_pred('*'), False))
            i += 1
            continue

        # Parse one atom.
        if ch == '.':
            pred = any_pred
            next_i = i + 1
        elif ch == '[':
            parsed = parse_class(i)
            if parsed is None:
                pred = literal_pred('[')
                next_i = i + 1
            else:
                pred, next_i = parsed
        else:
            pred = literal_pred(ch)
            next_i = i + 1

        # Check for a star suffix.
        if next_i < n and pattern[next_i] == '*':
            tokens.append((pred, True))
            i = next_i + 1
        else:
            tokens.append((pred, False))
            i = next_i

    m = len(text)
    k = len(tokens)
    # dp[j][t] is True if tokens[j:] can match text[t:].
    dp = [[False] * (m + 1) for _ in range(k + 1)]
    dp[k][m] = True

    for j in range(k - 1, -1, -1):
        pred, star = tokens[j]
        for t in range(m, -1, -1):
            if star:
                # Option 1: skip the starred element entirely.
                res = dp[j + 1][t]
                # Option 2: consume one char matching the element, stay on this token.
                if not res and t < m and pred(text[t]):
                    res = dp[j][t + 1]
                dp[j][t] = res
            else:
                dp[j][t] = (
                    t < m
                    and pred(text[t])
                    and dp[j + 1][t + 1]
                )

    return dp[0][0]
