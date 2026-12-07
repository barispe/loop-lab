import re

_MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}
_FULL = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5,
    "june": 6, "july": 7, "august": 8, "september": 9, "october": 10,
    "november": 11, "december": 12,
}


def _is_leap(y: int) -> bool:
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def _days_in_month(y: int, m: int) -> int:
    if m == 2:
        return 29 if _is_leap(y) else 28
    return 30 if m in (4, 6, 9, 11) else 31


def _month_from_name(name: str) -> int:
    n = name.lower()
    if n in _FULL:
        return _FULL[n]
    if n in _MONTHS:
        return _MONTHS[n]
    raise ValueError(f"unknown month name: {name!r}")


def _build(y: int, m: int, d: int) -> str:
    if y < 1 or y > 9999:
        raise ValueError("year out of range")
    if m < 1 or m > 12:
        raise ValueError("month out of range")
    if d < 1 or d > _days_in_month(y, m):
        raise ValueError("day out of range")
    return f"{y:04d}-{m:02d}-{d:02d}"


def parse_date(text: str) -> str:
    if not isinstance(text, str):
        raise ValueError("input must be a string")
    s = text.strip()
    if not s:
        raise ValueError("empty input")

    m = re.fullmatch(r"([0-9]{4})-([0-9]{2})-([0-9]{2})", s)
    if m:
        return _build(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    m = re.fullmatch(r"([0-9]{1,2})\.([0-9]{1,2})\.([0-9]{4})", s)
    if m:
        return _build(int(m.group(3)), int(m.group(2)), int(m.group(1)))

    m = re.fullmatch(r"([A-Za-z]+)\s+([0-9]{1,2}),\s*([0-9]{4})", s)
    if m:
        return _build(int(m.group(3)), _month_from_name(m.group(1)), int(m.group(2)))

    m = re.fullmatch(r"([0-9]{1,2})\s+([A-Za-z]+)\s+([0-9]{4})", s)
    if m:
        return _build(int(m.group(3)), _month_from_name(m.group(2)), int(m.group(1)))

    raise ValueError(f"unrecognized date format: {text!r}")
