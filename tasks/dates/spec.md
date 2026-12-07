Write `parse_date(text: str) -> str` that returns the date as ISO `YYYY-MM-DD`.

Accepted input formats (surrounding whitespace is ignored):
- ISO: `2024-03-05`
- Day first with dots: `05.03.2024` or `5.3.2024` (day.month.year)
- English month name: `March 5, 2024` and `5 March 2024`; month names are case-insensitive and
  may be the full name or the 3-letter abbreviation (`Mar 5, 2024`, `5 mar 2024`)

The date must exist in the Gregorian calendar (leap years: divisible by 4, except centuries unless
divisible by 400). Raise `ValueError` for anything else: impossible dates, unknown month names,
other formats, empty input.
