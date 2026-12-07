from _harness import eq, raises
from solution import parse_csv_row

def test_escaped_quote(): eq(parse_csv_row('"she said ""hi""",ok'), ['she said "hi"', "ok"], "escaped quotes")
def test_empty_middle(): eq(parse_csv_row("a,,b"), ["a", "", "b"], "a,,b")
def test_trailing_empty(): eq(parse_csv_row("a,b,"), ["a", "b", ""], "a,b,")
def test_empty_line(): eq(parse_csv_row(""), [""], "empty line")
def test_quoted_empty(): eq(parse_csv_row('"",x'), ["", "x"], "quoted empty")
def test_keep_spaces(): eq(parse_csv_row(" a , b "), [" a ", " b "], "spaces")
def test_only_commas(): eq(parse_csv_row(",,"), ["", "", ""], ",,")
def test_unterminated(): raises(ValueError, parse_csv_row, '"abc,d', label="unterminated")
def test_junk_after_quote(): raises(ValueError, parse_csv_row, '"a"b,c', label='"a"b')
