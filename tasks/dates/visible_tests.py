from _harness import eq
from solution import parse_date

def test_iso(): eq(parse_date("2024-03-05"), "2024-03-05", "iso")
def test_dots(): eq(parse_date("05.03.2024"), "2024-03-05", "dots")
def test_month_name(): eq(parse_date("March 5, 2024"), "2024-03-05", "March 5, 2024")
