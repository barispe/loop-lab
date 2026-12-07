"""Parse human-friendly duration strings into a whole number of seconds.

Supported formats:
    "90"            -> 90 seconds (bare number)
    "1h30m"         -> 5400
    "1h 30m 5s"     -> 5405
    "2d4h"          -> 187200
    "1.5h"          -> 5400
    "45 min"        -> 2700
    "2:30"          -> 150   (MM:SS)
    "1:02:03"       -> 3723  (HH:MM:SS)
    "-5m"           -> -300

Fractional results are truncated toward zero. Raises ValueError for
empty or malformed input.
"""

import re

_UNIT_SECONDS = {
    "d": 86400,
    "h": 3600,
    "m": 60,
    "s": 1,
}

_UNIT_ALIASES = {
    "day": "d", "days": "d", "d": "d",
    "hour": "h", "hours": "h", "hr": "h", "hrs": "h", "h": "h",
    "minute": "m", "minutes": "m", "min": "m", "mins": "m", "m": "m",
    "second": "s", "seconds": "s", "sec": "s", "secs": "s", "s": "s",
}

_TOKEN_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(days?|d|hours?|hrs?|h|minutes?|mins?|m|seconds?|secs?|s)",
    re.IGNORECASE,
)
_NUMBER_RE = re.compile(r"\d+(?:\.\d+)?")


def _parse_colon(body: str) -> int:
    parts = body.split(":")
    if len(parts) not in (2, 3):
        raise ValueError(f"invalid duration: {body!r}")
    if not all(part.isdigit() for part in parts):
        raise ValueError(f"invalid duration: {body!r}")
    values = [int(part) for part in parts]
    # Every component after the leading one is minutes/seconds and must be < 60.
    for v in values[1:]:
        if v >= 60:
            raise ValueError(f"invalid duration: {body!r}")
    if len(values) == 2:
        minutes, seconds = values
        return minutes * 60 + seconds
    hours, minutes, seconds = values
    return hours * 3600 + minutes * 60 + seconds


def _parse_units(body: str) -> float:
    pos = 0
    total = 0.0
    length = len(body)
    matched_any = False
    while pos < length:
        # Skip whitespace between tokens.
        while pos < length and body[pos].isspace():
            pos += 1
        if pos >= length:
            break
        match = _TOKEN_RE.match(body, pos)
        if not match:
            raise ValueError(f"invalid duration: {body!r}")
        amount = float(match.group(1))
        unit_key = _UNIT_ALIASES[match.group(2).lower()]
        total += amount * _UNIT_SECONDS[unit_key]
        matched_any = True
        pos = match.end()
    if not matched_any:
        raise ValueError(f"invalid duration: {body!r}")
    return total


def parse_duration(text: str) -> int:
    """Convert a duration string into a whole number of seconds."""
    if not isinstance(text, str):
        raise ValueError(f"duration must be a string, got {type(text).__name__}")

    stripped = text.strip()
    if not stripped:
        raise ValueError("empty duration")

    sign = 1
    body = stripped
    if body[0] in "+-":
        if body[0] == "-":
            sign = -1
        body = body[1:].lstrip()
        if not body:
            raise ValueError(f"invalid duration: {text!r}")

    if ":" in body:
        seconds = _parse_colon(body)
        return sign * seconds

    if _NUMBER_RE.fullmatch(body):
        # Bare number: interpreted as seconds.
        return sign * int(float(body))

    total = _parse_units(body)
    return sign * int(total)
