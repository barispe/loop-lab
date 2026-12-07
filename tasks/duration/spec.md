Write `parse_duration(text: str) -> int` returning total seconds for strings like
"90s", "15m", "2h", "1h30m", "1h 30m 15s", "1d2h". Units: d, h, m, s. Whitespace between parts
is allowed. Raise `ValueError` for empty strings, unknown units, or leftover text.
