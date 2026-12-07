from _harness import eq, raises
from solution import to_roman

def test_one(): eq(to_roman(1), "I", "1")
def test_four(): eq(to_roman(4), "IV", "4")
def test_nine(): eq(to_roman(9), "IX", "9")
def test_forty(): eq(to_roman(40), "XL", "40")
def test_ninety(): eq(to_roman(90), "XC", "90")
def test_1994(): eq(to_roman(1994), "MCMXCIV", "1994")
def test_zero_rejected(): raises(ValueError, to_roman, 0, label="0")
