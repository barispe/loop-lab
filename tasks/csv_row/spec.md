Write `parse_csv_row(line: str) -> list[str]` that splits ONE CSV line into fields (RFC 4180 style),
without using the `csv` module.

- Fields are separated by `,`. Whitespace is part of the field and is kept as is.
- A field may be wrapped in double quotes; inside quotes, commas are literal and `""` means one `"`.
  The surrounding quotes are not part of the value.
- Empty fields are allowed anywhere, including at the end: `a,,b` → `["a", "", "b"]`, `a,` → `["a", ""]`.
  The empty string is one empty field: `""` (empty line) → `[""]`.
- Raise `ValueError` for an unterminated quoted field, or for characters directly after a closing
  quote other than `,` or end of line (e.g. `"a"b`).
