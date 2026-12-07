from _harness import eq
from solution import evaluate

def test_add(): eq(evaluate("1+2"), 3.0, "1+2")
def test_precedence(): eq(evaluate("2*3+4"), 10.0, "2*3+4")
def test_parens(): eq(evaluate("(1+2)*3"), 9.0, "(1+2)*3")
