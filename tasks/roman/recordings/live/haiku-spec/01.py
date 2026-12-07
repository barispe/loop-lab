_ROMAN_TABLE = (
    (1000, "M"),
    (900, "CM"),
    (500, "D"),
    (400, "CD"),
    (100, "C"),
    (90, "XC"),
    (50, "L"),
    (40, "XL"),
    (10, "X"),
    (9, "IX"),
    (5, "V"),
    (4, "IV"),
    (1, "I"),
)


def to_roman(n: int) -> str:
    """Convert an integer in the range 1..3999 to a Roman numeral.

    Uses standard subtractive notation (4 -> "IV", 9 -> "IX", 40 -> "XL",
    90 -> "XC", 400 -> "CD", 900 -> "CM").

    Raises:
        ValueError: if n is not an integer in the range 1..3999 inclusive.
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise ValueError(f"expected an integer in 1..3999, got {n!r}")
    if not 1 <= n <= 3999:
        raise ValueError(f"value out of range 1..3999: {n}")

    parts = []
    remaining = n
    for value, symbol in _ROMAN_TABLE:
        count, remaining = divmod(remaining, value)
        parts.append(symbol * count)
        if remaining == 0:
            break
    return "".join(parts)
