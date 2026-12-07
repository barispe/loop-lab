def parse_csv_row(line: str) -> list[str]:
    """Parse a single CSV row into a list of fields.

    Supports comma separators, double-quoted fields (which may contain
    commas), and escaped quotes written as "".
    A trailing newline is ignored.
    """
    if line.endswith("\r\n"):
        line = line[:-2]
    elif line.endswith("\n") or line.endswith("\r"):
        line = line[:-1]

    fields = []
    buf = []
    i = 0
    n = len(line)
    in_quotes = False

    while i < n:
        c = line[i]
        if in_quotes:
            if c == '"':
                if i + 1 < n and line[i + 1] == '"':
                    buf.append('"')
                    i += 1
                else:
                    in_quotes = False
            else:
                buf.append(c)
        else:
            if c == '"':
                in_quotes = True
            elif c == ",":
                fields.append("".join(buf))
                buf = []
            else:
                buf.append(c)
        i += 1

    fields.append("".join(buf))
    return fields
