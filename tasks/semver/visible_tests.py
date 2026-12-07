from _harness import eq
from solution import compare

def test_patch(): eq(compare("1.0.0", "1.0.1"), -1, "1.0.0 < 1.0.1")
def test_equal(): eq(compare("2.1.3", "2.1.3"), 0, "equal")
def test_major(): eq(compare("2.0.0", "1.9.9"), 1, "2.0.0 > 1.9.9")
