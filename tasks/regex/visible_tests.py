from _harness import eq
from solution import match

def test_literal(): eq(match("abc", "abc"), True, "abc")
def test_dot_star(): eq(match("a.*c", "abbbc"), True, "a.*c")
def test_class(): eq(match("[a-c]x", "bx"), True, "[a-c]x")
