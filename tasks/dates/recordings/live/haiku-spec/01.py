import datetime
import re

_MONTHS = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,
}
# Add 3-letter abbreviations (e.g. "mar", "sep").
for _name, _num in list(_MONTHS.items()):
    _MONTHS[_name[:3]] = _num

_ISO_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})", re.ASCII)
_DOTTED_RE = re.compile(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", re.ASCII)
_MONTH_FIRST_RE = re.compile(r"([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})", re.ASCII)
_DAY_FIRST_RE = re.compile(r"(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", re.ASCII)


def _month_number(name: str) -> int:
    number = _MONTHS.get(name.lower())
    if number is None:
        raise ValueError(f"unknown month name: {name!r}")
    return number


def _build(year: int, month: int, day: int) -> str:
    try:
        date = datetime.date(year, month, day)
    except ValueError as exc:
        raise ValueError(
            f"impossible date: {year:04d}-{month:02d}-{day:02d}"
        ) from exc
    return f"{date.year:04d}-{date.month:02d}-{date.day:02d}"


def parse_date(text: str) -> str:
    if not isinstance(text, str):
        raise ValueError("input must be a string")

    s = text.strip()
    if not s:
        raise ValueError("empty input")

    m = _ISO_RE.fullmatch(s)
    if m:
        year, month, day = (int(g) for g in m.groups())
        return _build(year, month, day)

    m = _DOTTED_RE.fullmatch(s)
    if m:
        day, month, year = (int(g) for g in m.groups())
        return _build(year, month, day)

    m = _MONTH_FIRST_RE.fullmatch(s)
    if m:
        month = _month_number(m.group(1))
        day = int(m.group(2))
        year = int(m.group(3))
        return _build(year, month, day)

    m = _DAY_FIRST_RE.fullmatch(s)
    if m:
        day = int(m.group(1))
        month = _month_number(m.group(2))
        year = int(m.group(3))
        return _build(year, month, day)

    raise ValueError(f"unrecognized date format: {text!r}")
