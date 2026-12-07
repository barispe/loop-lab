import re

_NUMBER_RE = re.compile(r"(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?")


def _tokenize(text):
    tokens = []
    i = 0
    n = len(text)
    while i < n:
        c = text[i]
        if c.isspace():
            i += 1
            continue
        if c == "*" and text[i + 1:i + 2] == "*":
            tokens.append("**")
            i += 2
            continue
        if c in "+-*/^()":
            tokens.append(c)
            i += 1
            continue
        m = _NUMBER_RE.match(text, i)
        if m:
            tokens.append(float(m.group()))
            i = m.end()
            continue
        raise ValueError(f"unexpected character {c!r} at position {i}")
    return tokens


class _Parser:
    # Grammar:
    #   expr    := term (('+' | '-') term)*
    #   term    := unary (('*' | '/') unary)*
    #   unary   := ('+' | '-') unary | power
    #   power   := atom (('**' | '^') unary)?
    #   atom    := NUMBER | '(' expr ')'

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def _peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def _next(self):
        tok = self._peek()
        if tok is None:
            raise ValueError("unexpected end of expression")
        self.pos += 1
        return tok

    def parse(self):
        value = self._expr()
        if self._peek() is not None:
            raise ValueError(f"unexpected token {self._peek()!r}")
        return value

    def _expr(self):
        value = self._term()
        while self._peek() in ("+", "-"):
            op = self._next()
            rhs = self._term()
            value = value + rhs if op == "+" else value - rhs
        return value

    def _term(self):
        value = self._unary()
        while self._peek() in ("*", "/"):
            op = self._next()
            rhs = self._unary()
            value = value * rhs if op == "*" else value / rhs
        return value

    def _unary(self):
        if self._peek() in ("+", "-"):
            op = self._next()
            value = self._unary()
            return -value if op == "-" else value
        return self._power()

    def _power(self):
        base = self._atom()
        if self._peek() in ("**", "^"):
            self._next()
            exponent = self._unary()
            result = base ** exponent
            if isinstance(result, complex):
                raise ValueError("result is not a real number")
            return result
        return base

    def _atom(self):
        tok = self._next()
        if isinstance(tok, float):
            return tok
        if tok == "(":
            value = self._expr()
            if self._next() != ")":
                raise ValueError("expected ')'")
            return value
        raise ValueError(f"unexpected token {tok!r}")


def evaluate(expr: str) -> float:
    """Evaluate an arithmetic expression and return the result as a float.

    Supports numbers (integers, decimals, scientific notation), the operators
    +, -, *, /, ** (also ^ as exponentiation), unary plus/minus, and
    parentheses. Whitespace is ignored. Raises ValueError for malformed input
    and ZeroDivisionError for division by zero.
    """
    if not isinstance(expr, str):
        raise TypeError("expr must be a string")
    tokens = _tokenize(expr)
    if not tokens:
        raise ValueError("empty expression")
    return float(_Parser(tokens).parse())
