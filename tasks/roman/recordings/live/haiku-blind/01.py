def to_roman(n: int) -> str:
    """Convert an integer in the range 1..3999 to a Roman numeral string.

    Raises:
        TypeError: if n is not an int (bool is rejected too).
        ValueError: if n is outside 1..3999.
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"expected int, got {type(n).__name__}")
    if not 1 <= n <= 3999:
        raise ValueError(f"value must be between 1 and 3999, got {n}")

    values = (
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

    result = []
    remaining = n
    for value, symbol in values:
        count, remaining = divmod(remaining, value)
        result.append(symbol * count)
    return "".join(result)
