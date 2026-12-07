from _harness import eq
from solution import parse_csv_row

def test_simple(): eq(parse_csv_row("a,b,c"), ["a", "b", "c"], "a,b,c")
def test_quoted_comma(): eq(parse_csv_row('x,"hello, world",y'), ["x", "hello, world", "y"], "quoted comma")
def test_numbers(): eq(parse_csv_row("1,2.5,-3"), ["1", "2.5", "-3"], "numbers")
