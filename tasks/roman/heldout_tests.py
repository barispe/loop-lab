from _harness import eq, raises
from solution import to_roman

def test_max(): eq(to_roman(3999), "MMMCMXCIX", "3999")
def test_444(): eq(to_roman(444), "CDXLIV", "444")
def test_2024(): eq(to_roman(2024), "MMXXIV", "2024")
def test_too_big(): raises(ValueError, to_roman, 4000, label="4000")
def test_negative(): raises(ValueError, to_roman, -5, label="-5")
