from typing import List, Optional, Tuple, Union

Token = Tuple[str, Optional[float]]
Node = tuple


def _tokenize(expr: str) -> List[Token]:
    tokens: List[Token] = []
    i = 0
    n = len(expr)
    while i < n:
        c = expr[i]
        if c.isspace():
            i += 1
        elif c in "+-*/()":
            tokens.append((c, None))
            i += 1
        elif ("0" <= c <= "9") or c == ".":
            start = i
            seen_dot = False
            digits = 0
            while i < n and (("0" <= expr[i] <= "9") or expr[i] == "."):
                if expr[i] == ".":
                    if seen_dot:
                        raise ValueError(f"malformed number at position {start}")
                    seen_dot = True
                else:
                    digits += 1
                i += 1
            if digits == 0:
                raise ValueError(f"malformed number at position {start}")
            tokens.append(("NUM", float(expr[start:i])))
        else:
            raise ValueError(f"unexpected character {c!r} at position {i}")
    return tokens


class _Parser:
    """Recursive-descent parser producing a tree; evaluation happens afterwards.

    Grammar:
        expr    := term (('+' | '-') term)*
        term    := unary (('*' | '/') unary)*
        unary   := ('+' | '-') unary | primary
        primary := NUMBER | '(' expr ')'
    """

    def __init__(self, tokens: List[Token]):
        self._tokens = tokens
        self._pos = 0

    def _peek(self) -> Optional[str]:
        if self._pos < len(self._tokens):
            return self._tokens[self._pos][0]
        return None

    def _advance(self) -> Token:
        tok = self._tokens[self._pos]
        self._pos += 1
        return tok

    def parse(self) -> Node:
        if not self._tokens:
            raise ValueError("empty expression")
        node = self._parse_expr()
        if self._pos != len(self._tokens):
            kind = self._tokens[self._pos][0]
            raise ValueError(f"unexpected token {kind!r}")
        return node

    def _parse_expr(self) -> Node:
        node = self._parse_term()
        while self._peek() in ("+", "-"):
            op = self._advance()[0]
            rhs = self._parse_term()
            node = ("bin", op, node, rhs)
        return node

    def _parse_term(self) -> Node:
        node = self._parse_unary()
        while self._peek() in ("*", "/"):
            op = self._advance()[0]
            rhs = self._parse_unary()
            node = ("bin", op, node, rhs)
        return node

    def _parse_unary(self) -> Node:
        if self._peek() == "-":
            self._advance()
            return ("neg", self._parse_unary())
        if self._peek() == "+":
            self._advance()
            return self._parse_unary()
        return self._parse_primary()

    def _parse_primary(self) -> Node:
        kind = self._peek()
        if kind == "NUM":
            _, value = self._advance()
            return ("num", value)
        if kind == "(":
            self._advance()
            node = self._parse_expr()
            if self._peek() != ")":
                raise ValueError("unbalanced parentheses: expected ')'")
            self._advance()
            return node
        if kind is None:
            raise ValueError("unexpected end of expression")
        raise ValueError(f"unexpected token {kind!r}")


def _evaluate_node(node: Node) -> float:
    kind = node[0]
    if kind == "num":
        return node[1]
    if kind == "neg":
        return -_evaluate_node(node[1])
    if kind == "bin":
        _, op, lhs_node, rhs_node = node
        lhs = _evaluate_node(lhs_node)
        rhs = _evaluate_node(rhs_node)
        if op == "+":
            return lhs + rhs
        if op == "-":
            return lhs - rhs
        if op == "*":
            return lhs * rhs
        if op == "/":
            if rhs == 0:
                raise ZeroDivisionError("division by zero")
            return lhs / rhs
    raise ValueError(f"unknown node {kind!r}")


def evaluate(expr: str) -> float:
    """Evaluate an arithmetic expression without using eval/exec/compile/ast."""
    if not isinstance(expr, str):
        raise ValueError("expression must be a string")
    tokens = _tokenize(expr)
    tree = _Parser(tokens).parse()
    return float(_evaluate_node(tree))
