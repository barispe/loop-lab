Write `match(pattern: str, text: str) -> bool` implementing a small regex subset, WITHOUT the `re` module.
The pattern must match the WHOLE text (implicit anchors at both ends).

Supported syntax:
- a literal character matches itself
- `.` matches any single character
- `*`, `+`, `?` apply to the preceding atom (zero or more, one or more, zero or one)
- character classes: `[abc]`, ranges `[a-z0-9]`, negated `[^abc]`
- `\` makes the next character literal (`\.`, `\*`, `\\`, `\[`)
- every other character, including `(`, `)`, `|`, `{`, `}`, `^` and `$` outside a class, is a literal

Raise `ValueError` for an invalid pattern: a quantifier with nothing to apply to (at the start, or right
after another quantifier), an unterminated class, or a trailing lone `\`.
