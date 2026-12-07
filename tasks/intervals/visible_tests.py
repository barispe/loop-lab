from _harness import eq
from solution import merge

def test_overlap(): eq(merge([(1, 3), (2, 6)]), [(1, 6)], "overlap")
def test_disjoint(): eq(merge([(1, 2), (5, 6)]), [(1, 2), (5, 6)], "disjoint")
def test_three(): eq(merge([(1, 4), (2, 5), (7, 9)]), [(1, 5), (7, 9)], "three")
