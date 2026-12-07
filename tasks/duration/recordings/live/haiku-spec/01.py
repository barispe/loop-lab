import re

_UNIT_SECONDS = {
    "d": 86400,
    "h": 3600,
    "m": 60,
    "s": 1,
}

_PART_RE = re.compile(r"\s*([0-9]+)\s*([A-Za-z]+)")


def parse_duration(text: str) -> int:
    """Parse a duration string such as "90s", "1h30m", or "1d 2h" into seconds.

    Supported units: d (days), h (hours), m (minutes), s (seconds).
    Whitespace is allowed between parts and around the whole string.

    Raises:
        ValueError: if the string is empty, contains an unknown unit,
            or contains text that is not part of a valid duration.
    """
    stripped = text.strip()
    if not stripped:
        raise ValueError("empty duration string")

    total = 0
    pos = 0
    length = len(stripped)

    while pos < length:
        match = _PART_RE.match(stripped, pos)
        if match is None:
            raise ValueError(
                f"invalid or leftover text in duration: {stripped[pos:]!r}"
            )

        amount, unit = match.group(1), match.group(2)
        if unit not in _UNIT_SECONDS:
            raise ValueError(f"unknown unit {unit!r} in duration {text!r}")

        total += int(amount) * _UNIT_SECONDS[unit]
        pos = match.end()

    return total
