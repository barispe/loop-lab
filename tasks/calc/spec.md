Write `evaluate(expr: str) -> float` that evaluates an arithmetic expression, WITHOUT using
`eval`, `exec`, `compile` or the `ast` module.

- Numbers: non-negative integers or decimals (`3`, `2.5`, `.5`). Result is returned as a float.
- Operators: `+ - * /` and parentheses. `*` and `/` bind tighter than `+` and `-`; operators of
  equal precedence are left-associative (`8 / 4 / 2` = 1, `2 - 3 - 4` = -5).
- Unary minus and plus are allowed before a number or parenthesis (`-3`, `2 * -3`, `-(1 + 2)`).
- Whitespace between tokens is ignored.
- Division by zero raises `ZeroDivisionError`. Any malformed input (empty, unbalanced parentheses,
  dangling operator, unknown characters or names) raises `ValueError`.
