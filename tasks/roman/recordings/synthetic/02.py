def to_roman(n):
    if n < 1:
        raise ValueError("n must be >= 1")
    values = [(1000, "M"), (500, "D"), (100, "C"), (50, "L"), (10, "X"),
              (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    out = ""
    for value, sym in values:
        while n >= value:
            out += sym
            n -= value
    return out
