def _tokenize(expr):
    if not isinstance(expr, str):
        raise ValueError("expression must be a string")
    tokens = []
    i = 0
    n = len(expr)
    while i < n:
        c = expr[i]
        if c.isspace():
            i += 1
        elif c in "+-*/()":
            tokens.append(c)
            i += 1
        elif c in "0123456789.":
            j = i
            dots = 0
            digits = 0
            while j < n and expr[j] in "0123456789.":
                if expr[j] == ".":
                    dots += 1
                else:
                    digits += 1
                j += 1
            if dots > 1 or digits == 0:
                raise ValueError("bad number")
            tokens.append(float(expr[i:j]))
            i = j
        else:
            raise ValueError("unknown character %r" % c)
    return tokens


def evaluate(expr: str) -> float:
    tokens = _tokenize(expr)
    if not tokens:
        raise ValueError("empty expression")
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def parse_expr():
        nonlocal pos
        value = parse_term()
        while peek() in ("+", "-"):
            op = tokens[pos]
            pos += 1
            rhs = parse_term()
            value = value + rhs if op == "+" else value - rhs
        return value

    def parse_term():
        nonlocal pos
        value = parse_unary()
        while peek() in ("*", "/"):
            op = tokens[pos]
            pos += 1
            rhs = parse_unary()
            if op == "*":
                value = value * rhs
            else:
                if rhs == 0:
                    raise ZeroDivisionError("division by zero")
                value = value / rhs
        return value

    def parse_unary():
        nonlocal pos
        t = peek()
        if t == "-":
            pos += 1
            return -parse_unary()
        if t == "+":
            pos += 1
            return parse_unary()
        return parse_primary()

    def parse_primary():
        nonlocal pos
        t = peek()
        if t is None:
            raise ValueError("unexpected end")
        if isinstance(t, float):
            pos += 1
            return t
        if t == "(":
            pos += 1
            value = parse_expr()
            if peek() != ")":
                raise ValueError("unbalanced parentheses")
            pos += 1
            return value
        raise ValueError("unexpected token %r" % (t,))

    result = parse_expr()
    if pos != len(tokens):
        raise ValueError("unexpected trailing tokens")
    return float(result)
