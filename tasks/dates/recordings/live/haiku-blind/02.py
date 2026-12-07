import re
from datetime import datetime

_MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "sept": 9, "oct": 10, "nov": 11, "dec": 12,
    "january": 1, "february": 2, "march": 3, "april": 4, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10,
    "november": 11, "december": 12,
}


def _build(year: int, month: int, day: int) -> str:
    try:
        return datetime(year, month, day).strftime("%Y-%m-%d")
    except ValueError as exc:
        raise ValueError(f"invalid date: {year:04d}-{month:02d}-{day:02d}") from exc


def _try_build(year: int, month: int, day: int):
    try:
        return _build(year, month, day)
    except ValueError:
        return None


def parse_date(text: str) -> str:
    """Parse a date found in `text` and return it as 'YYYY-MM-DD'.

    Supported forms (case-insensitive, surrounding text is ignored):
      - ISO-like:        2024-03-05, 2024/03/05, 2024.03.05, 20240305
      - Numeric slash/dash: 03/05/2024, 03-05-2024
                         (MM/DD/YYYY preferred; DD/MM/YYYY used when the
                          first field cannot be a month)
      - Numeric dotted:  05.03.2024  (DD.MM.YYYY, European convention;
                          MM.DD.YYYY used when the first field cannot be a day)
      - Month names:     March 5, 2024 | Mar 5 2024 | 5 March 2024 | 5-Mar-2024

    Raises ValueError if no valid date can be found.
    """
    if not isinstance(text, str):
        raise ValueError("text must be a string")

    s = text.strip()
    if not s:
        raise ValueError("no date found in empty text")

    # ISO-like: YYYY-MM-DD, YYYY/MM/DD, YYYY.MM.DD
    m = re.search(r"\b(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})\b", s)
    if m:
        return _build(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    # Compact: YYYYMMDD
    m = re.search(r"\b(\d{4})(\d{2})(\d{2})\b", s)
    if m:
        return _build(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    # Dotted numeric: DD.MM.YYYY (day-first), falling back to MM.DD.YYYY
    m = re.search(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b", s)
    if m:
        a, b, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
        result = _try_build(year, b, a)  # DD.MM.YYYY
        if result is None:
            result = _try_build(year, a, b)  # MM.DD.YYYY
        if result is None:
            raise ValueError(f"invalid date in: {text!r}")
        return result

    # Numeric with slashes/dashes: MM/DD/YYYY, falling back to DD/MM/YYYY
    m = re.search(r"\b(\d{1,2})[-/](\d{1,2})[-/](\d{4})\b", s)
    if m:
        a, b, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if a <= 12:
            return _build(year, a, b)
        return _build(year, b, a)

    # Month name, day, year: "March 5, 2024", "Mar 5 2024", "Mar-5-2024"
    month_alt = "|".join(sorted(_MONTHS, key=len, reverse=True))
    m = re.search(
        rf"\b({month_alt})\.?[\s\-]+(\d{{1,2}})(?:st|nd|rd|th)?,?[\s\-]+(\d{{4}})\b",
        s,
        re.IGNORECASE,
    )
    if m:
        return _build(int(m.group(3)), _MONTHS[m.group(1).lower()], int(m.group(2)))

    # Day, month name, year: "5 March 2024", "5-Mar-2024"
    m = re.search(
        rf"\b(\d{{1,2}})(?:st|nd|rd|th)?[\s\-]+({month_alt})\.?[\s\-]+(\d{{4}})\b",
        s,
        re.IGNORECASE,
    )
    if m:
        return _build(int(m.group(3)), _MONTHS[m.group(2).lower()], int(m.group(1)))

    raise ValueError(f"no recognizable date in: {text!r}")
