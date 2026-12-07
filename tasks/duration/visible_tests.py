from _harness import eq, raises
from solution import parse_duration

def test_seconds(): eq(parse_duration("90s"), 90, "90s")
def test_minutes(): eq(parse_duration("15m"), 900, "15m")
def test_combo(): eq(parse_duration("1h30m"), 5400, "1h30m")
def test_spaces(): eq(parse_duration("1h 30m 15s"), 5415, "1h 30m 15s")
def test_days(): eq(parse_duration("1d2h"), 93600, "1d2h")
def test_garbage(): raises(ValueError, parse_duration, "1h banana", label="1h banana")
