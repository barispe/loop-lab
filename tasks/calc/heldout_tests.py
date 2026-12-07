from _harness import eq, raises
from solution import evaluate

def test_left_assoc_sub(): eq(evaluate("2-3-4"), -5.0, "2-3-4")
def test_left_assoc_div(): eq(evaluate("8/4/2"), 1.0, "8/4/2")
def test_unary_minus(): eq(evaluate("-3+5"), 2.0, "-3+5")
def test_unary_after_op(): eq(evaluate("2*-3"), -6.0, "2*-3")
def test_unary_paren(): eq(evaluate("-(1+2)"), -3.0, "-(1+2)")
def test_decimal(): eq(evaluate(".5*4"), 2.0, ".5*4")
def test_spaces(): eq(evaluate("  1 +  2 * ( 3 - 1 ) "), 5.0, "spaces")
def test_div_zero(): raises(ZeroDivisionError, evaluate, "1/0", label="1/0")
def test_dangling(): raises(ValueError, evaluate, "2+", label="2+")
def test_unbalanced(): raises(ValueError, evaluate, "(1+2", label="(1+2")
def test_empty(): raises(ValueError, evaluate, "", label="empty")
def test_names_rejected(): raises(ValueError, evaluate, "__import__('os')", label="names")
def test_two_numbers(): raises(ValueError, evaluate, "1 2", label="1 2")
