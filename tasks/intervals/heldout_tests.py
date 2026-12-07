from _harness import eq, raises
from solution import merge

def test_unsorted(): eq(merge([(8, 10), (1, 3), (2, 4)]), [(1, 4), (8, 10)], "unsorted")
def test_touching(): eq(merge([(1, 3), (3, 5)]), [(1, 5)], "touching")
def test_gap_of_one(): eq(merge([(1, 2), (3, 4)]), [(1, 2), (3, 4)], "gap of one")
def test_contained(): eq(merge([(1, 10), (2, 3), (4, 5)]), [(1, 10)], "contained")
def test_point(): eq(merge([(4, 4), (1, 2)]), [(1, 2), (4, 4)], "point")
def test_point_touch(): eq(merge([(1, 4), (4, 4)]), [(1, 4)], "point touching")
def test_negative(): eq(merge([(-5, -1), (-2, 3)]), [(-5, 3)], "negative")
def test_empty(): eq(merge([]), [], "empty")
def test_tuples(): eq(all(type(x) is tuple for x in merge([[1, 2], [2, 3]])), True, "returns tuples")
def test_no_mutation():
    data = [(5, 6), (1, 2)]
    merge(data)
    eq(data, [(5, 6), (1, 2)], "input unchanged")
def test_invalid(): raises(ValueError, merge, [(1, 2), (5, 3)], label="(5, 3)")
def test_chain(): eq(merge([(1, 2), (2, 3), (3, 4), (10, 11)]), [(1, 4), (10, 11)], "chain")
