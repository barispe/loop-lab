def match(pattern: str, text: str) -> bool:
    """
    Return True if `pattern` matches the entire `text`.

    Supported syntax:
      - '.'  matches any single character.
      - 'c*' matches zero or more occurrences of the preceding element c
             (c may be a literal character or '.').
      - Any other character matches itself literally.

    A '*' with no preceding element is treated as a literal '*'.
    """
    # Tokenize the pattern into (element, star) pairs.
    tokens = []
    i = 0
    n = len(pattern)
    while i < n:
        ch = pattern[i]
        if ch == '*' and not tokens:
            # Leading '*' with nothing to repeat: treat as literal.
            tokens.append(('*', False))
            i += 1
            continue
        if i + 1 < n and pattern[i + 1] == '*' and ch != '*':
            tokens.append((ch, True))
            i += 2
        elif ch == '*' and tokens and tokens[-1][1]:
            # Consecutive '*' after a starred element: redundant, skip.
            i += 1
        else:
            tokens.append((ch, False))
            i += 1

    def char_matches(elem: str, c: str) -> bool:
        return elem == '.' or elem == c

    m = len(text)
    k = len(tokens)
    # dp[j][t] is True if tokens[j:] can match text[t:].
    dp = [[False] * (m + 1) for _ in range(k + 1)]
    dp[k][m] = True

    for j in range(k - 1, -1, -1):
        elem, star = tokens[j]
        for t in range(m, -1, -1):
            if star:
                # Option 1: skip the starred element entirely.
                res = dp[j + 1][t]
                # Option 2: consume one char matching elem, stay on same token.
                if not res and t < m and char_matches(elem, text[t]):
                    res = dp[j][t + 1]
                dp[j][t] = res
            else:
                dp[j][t] = (
                    t < m
                    and char_matches(elem, text[t])
                    and dp[j + 1][t + 1]
                )

    return dp[0][0]
