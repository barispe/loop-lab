import re

_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_PART = re.compile(r"\s*(\d+)\s*([a-zA-Z]+)")


def parse_duration(text: str) -> int:
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    if not text.strip():
        raise ValueError("empty duration string")

    pos = 0
    total = 0
    while pos < len(text):
        if not text[pos:].strip():
            break
        m = _PART.match(text, pos)
        if not m:
            raise ValueError(f"invalid duration: {text!r}")
        unit = m.group(2)
        if unit not in _UNITS:
            raise ValueError(f"unknown unit {unit!r} in {text!r}")
        total += int(m.group(1)) * _UNITS[unit]
        pos = m.end()
    return total
