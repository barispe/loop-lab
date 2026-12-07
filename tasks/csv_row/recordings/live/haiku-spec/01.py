def parse_csv_row(line: str) -> list[str]:
    """Split one RFC 4180-style CSV line into fields without the csv module."""
    fields: list[str] = []
    i = 0
    n = len(line)

    while True:
        if i < n and line[i] == '"':
            # Quoted field: commas are literal, "" is an escaped quote.
            i += 1
            buf: list[str] = []
            while True:
                if i >= n:
                    raise ValueError("unterminated quoted field")
                c = line[i]
                if c == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        buf.append('"')
                        i += 2
                    else:
                        i += 1  # consume closing quote
                        break
                else:
                    buf.append(c)
                    i += 1
            fields.append("".join(buf))

            # Only a comma or end of line may follow a closing quote.
            if i < n and line[i] != ",":
                raise ValueError(
                    f"unexpected character {line[i]!r} after closing quote at position {i}"
                )
        else:
            # Unquoted field: everything up to the next comma (whitespace kept).
            start = i
            while i < n and line[i] != ",":
                i += 1
            fields.append(line[start:i])

        if i >= n:
            break
        # line[i] is a comma separator; move past it. A trailing comma
        # produces a final empty field on the next iteration.
        i += 1

    return fields
