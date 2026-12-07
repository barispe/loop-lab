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


def parse_date(text: str) -> str:
    """Parse a date found in `text` and return it as 'YYYY-MM-DD'.

    Supported forms (case-insensitive, surrounding text is ignored):
      - ISO-like:        2024-03-05, 2024/03/05, 2024.03.05, 20240305
      - Numeric:         03/05/2024, 03-05-2024, 03.05.2024
                         (MM/DD/YYYY preferred; DD/MM/YYYY used when the
                          first field cannot be a month)
      - Month names:     March 5, 2024 | Mar 5 2024 | 5 March 2024 | 5-Mar-2024

    Raises ValueError if no valid date can be found.
    """
    if not isinstance(text, str):
        raise ValueError("text must be a string")

    s = text.strip()
    if not s:
        raise ValueError("no date found in empty text")

    # ISO-like: YYYY-MM-DD, YYYY/MM/DD, YYYY.MM.DD (optionally followed by time)
    m = re.search(r"\b(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})\b", s)
    if m:
        return _build(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    # Compact: YYYYMMDD
    m = re.search(r"\b(\d{4})(\d{2})(\d{2})\b", s)
    if m:
        return _build(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    # Numeric with separators: first/second/year
    m = re.search(r"\b(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})\b", s)
    if m:
        a, b, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if a <= 12:
            # Treat as MM/DD/YYYY
            return _build(year, a, b)
        # First field cannot be a month, so treat as DD/MM/YYYY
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
