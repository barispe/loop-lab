from _harness import eq, raises
from solution import parse_duration

def test_empty(): raises(ValueError, parse_duration, "", label="empty")
def test_unknown_unit(): raises(ValueError, parse_duration, "5y", label="5y")
def test_hours(): eq(parse_duration("2h"), 7200, "2h")
