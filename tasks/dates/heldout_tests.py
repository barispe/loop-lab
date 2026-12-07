from _harness import eq, raises
from solution import parse_date

def test_short_dots(): eq(parse_date("5.3.2024"), "2024-03-05", "5.3.2024")
def test_day_first_name(): eq(parse_date("5 March 2024"), "2024-03-05", "5 March 2024")
def test_abbrev_lower(): eq(parse_date("5 mar 2024"), "2024-03-05", "5 mar 2024")
def test_whitespace(): eq(parse_date("  Mar 5, 2024 "), "2024-03-05", "padded")
def test_leap_day(): eq(parse_date("2024-02-29"), "2024-02-29", "2024-02-29")
def test_not_leap(): raises(ValueError, parse_date, "2023-02-29", label="2023-02-29")
def test_century_not_leap(): raises(ValueError, parse_date, "29.02.1900", label="29.02.1900")
def test_century_leap(): eq(parse_date("29.02.2000"), "2000-02-29", "29.02.2000")
def test_april_31(): raises(ValueError, parse_date, "31.04.2024", label="31.04.2024")
def test_month_13(): raises(ValueError, parse_date, "2024-13-01", label="2024-13-01")
def test_unknown_month(): raises(ValueError, parse_date, "5 Marchy 2024", label="Marchy")
def test_empty(): raises(ValueError, parse_date, "", label="empty")
def test_us_slashes(): raises(ValueError, parse_date, "03/05/2024", label="slashes")
