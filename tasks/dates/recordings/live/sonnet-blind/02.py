import re
from datetime import datetime

_MONTHS = {
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
    "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7,
    "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10, "nov": 11, "november": 11, "dec": 12, "december": 12,
}


def _fmt(y, m, d):
    try:
        return datetime(int(y), int(m), int(d)).strftime("%Y-%m-%d")
    except ValueError:
        raise ValueError(f"Invalid date: {y}-{m}-{d}")


def parse_date(text: str) -> str:
    """Parse a date string into ISO format YYYY-MM-DD."""
    if not isinstance(text, str):
        raise ValueError("Input must be a string")
    s = text.strip()
    if not s:
        raise ValueError("Empty date string")

    # Strip time portion for ISO-like datetimes
    m = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})(?:[T\s].*)?$", s)
    if m:
        return _fmt(*m.groups())

    m = re.match(r"^(\d{4})[/.](\d{1,2})[/.](\d{1,2})$", s)
    if m:
        return _fmt(*m.groups())

    m = re.match(r"^(\d{4})(\d{2})(\d{2})$", s)
    if m:
        return _fmt(*m.groups())

    # Dots: European DD.MM.YYYY (fall back to MM.DD if second part > 12)
    m = re.match(r"^(\d{1,2})\.(\d{1,2})\.(\d{4})$", s)
    if m:
        a, b, y = int(m.group(1)), int(m.group(2)), m.group(3)
        if b > 12 and a <= 12:
            return _fmt(y, a, b)
        return _fmt(y, b, a)

    # Slashes/dashes: assume MM/DD/YYYY unless first > 12
    m = re.match(r"^(\d{1,2})[/\-](\d{1,2})[/\-](\d{4})$", s)
    if m:
        a, b, y = int(m.group(1)), int(m.group(2)), m.group(3)
        if a > 12:
            return _fmt(y, b, a)
        return _fmt(y, a, b)

    # Clean textual forms
    t = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", s, flags=re.I)
    t = t.replace(",", " ").replace(".", " ")
    t = re.sub(r"\s+", " ", t).strip()

    # "March 5 2024" / "Mar 5 2024"
    m = re.match(r"^([A-Za-z]+) (\d{1,2}) (\d{4})$", t)
    if m and m.group(1).lower() in _MONTHS:
        return _fmt(m.group(3), _MONTHS[m.group(1).lower()], m.group(2))

    # "5 March 2024"
    m = re.match(r"^(\d{1,2}) ([A-Za-z]+) (\d{4})$", t)
    if m and m.group(2).lower() in _MONTHS:
        return _fmt(m.group(3), _MONTHS[m.group(2).lower()], m.group(1))

    # "5-Mar-2024"
    m = re.match(r"^(\d{1,2})-([A-Za-z]+)-(\d{4})$", s)
    if m and m.group(2).lower() in _MONTHS:
        return _fmt(m.group(3), _MONTHS[m.group(2).lower()], m.group(1))

    raise ValueError(f"Unrecognized date format: {text!r}")
