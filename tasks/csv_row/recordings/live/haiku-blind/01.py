def parse_csv_row(line: str) -> list[str]:
    """Parse a single CSV row into a list of fields.

    Supports:
    - Comma-separated fields.
    - Double-quoted fields that may contain commas.
    - Escaped quotes inside quoted fields via doubled quotes ("").
    - Empty fields, including leading, trailing, and consecutive commas.
    - A trailing CR/LF, which is ignored.

    An empty line yields a single empty field, matching str.split(",").
    An unterminated quoted field is taken to run to the end of the line.
    """
    line = line.rstrip("\r\n")

    fields: list[str] = []
    current: list[str] = []
    in_quotes = False
    i = 0
    n = len(line)

    while i < n:
        ch = line[i]
        if in_quotes:
            if ch == '"':
                if i + 1 < n and line[i + 1] == '"':
                    current.append('"')
                    i += 2
                    continue
                in_quotes = False
            else:
                current.append(ch)
        else:
            if ch == '"' and not current:
                in_quotes = True
            elif ch == ",":
                fields.append("".join(current))
                current = []
            else:
                current.append(ch)
        i += 1

    fields.append("".join(current))
    return fields
