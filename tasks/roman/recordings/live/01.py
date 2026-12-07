_NUMERALS = (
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
    """Convert an integer in 1..3999 to a Roman numeral.

    Raises ValueError for values outside that range or non-integers.
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise ValueError("Input must be an integer between 1 and 3999")
    if n < 1 or n > 3999:
        raise ValueError("Input must be between 1 and 3999 inclusive")

    result = []
    for value, symbol in _NUMERALS:
        count, n = divmod(n, value)
        result.append(symbol * count)
        if n == 0:
            break
    return "".join(result)
