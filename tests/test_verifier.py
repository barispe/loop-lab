import pytest

from loop_lab.verifier import Verdict, verify
from conftest import GOOD

TESTS = """
def test_a(): eq(add(1, 2), 3, "a")
def test_b(): eq(add(0, 0), 0, "b")
"""


def test_all_pass(tf):
    v = verify(GOOD, tf(TESTS))
    assert (v.passed, v.total, v.failures) == (2, 2, [])
    assert v.ok and v.rate == 1.0


def test_partial_fail_with_messages(tf):
    v = verify("def add(a, b):\n    return a + b if a else 99\n", tf(TESTS))
    assert (v.passed, v.total) == (1, 2)
    assert not v.ok
    assert v.failures[0]["test"] == "test_b"
    assert "expected 0, got 99" in v.failures[0]["message"]
    assert v.rate == 0.5


def test_syntax_error_counts_all_failed(tf):
    v = verify("def add(a, b)\n    return a+b\n", tf(TESTS))
    assert (v.passed, v.total) == (0, 2)
    assert not v.ok
    assert v.failures and "SyntaxError" in v.failures[0]["message"]


def test_infinite_loop_times_out(tf):
    v = verify("def add(a, b):\n    while True: pass\n", tf(TESTS), timeout=2)
    assert (v.passed, v.total) == (0, 2)
    assert v.failures[0]["test"] == "<timeout>"


def test_infinite_loop_at_import_times_out(tf):
    v = verify("while True: pass\n", tf(TESTS), timeout=2)
    assert v.failures[0]["test"] == "<timeout>"


def test_wrong_exception_type(tf):
    t = tf("def test_r(): raises(ValueError, add, 1, 2, label='r')\n"
           "def test_w(): raises(ValueError, add, 'a')\n")
    v = verify("def add(a, b=None):\n    raise TypeError('bad')\n", t)
    assert v.passed == 0 and v.total == 2
    msgs = " ".join(f["message"] for f in v.failures)
    assert "expected ValueError, got TypeError" in msgs


def test_raises_nothing_raised(tf):
    t = tf("def test_r(): raises(ValueError, add, 1, 2, label='r')\n")
    v = verify(GOOD, t)
    assert "nothing raised" in v.failures[0]["message"]


def test_raises_correct_passes(tf):
    t = tf("def test_r(): raises(ValueError, add, 1, 2)\n")
    assert verify("def add(a, b):\n    raise ValueError\n", t).ok


def test_unexpected_exception_reports_type(tf):
    v = verify("def add(a, b):\n    return 1/0\n", tf("def test_z(): eq(add(1, 2), 3)\n"))
    assert "ZeroDivisionError" in v.failures[0]["message"]


def test_solution_cannot_see_original_dir(tf, tmp_path):
    # verification runs in a temp copy; the tests dir is not polluted
    before = set(tmp_path.iterdir())
    verify(GOOD, tf(TESTS))
    assert {p.name for p in set(tmp_path.iterdir()) - before} <= {"t.py"}


class TestVerdict:
    def test_signature_sorted_and_ignores_message(self):
        a = Verdict(1, 3, [{"test": "b", "message": "x"}, {"test": "a", "message": "y"}])
        b = Verdict(1, 3, [{"test": "a", "message": "different"}, {"test": "b", "message": "z"}])
        assert a.signature() == ("a", "b") == b.signature()

    def test_ok_and_rate(self):
        assert Verdict(3, 3).ok and Verdict(3, 3).rate == 1.0
        assert not Verdict(2, 3).ok
        assert Verdict(2, 4).rate == 0.5

    def test_zero_total_not_ok(self):
        v = Verdict(0, 0)
        assert not v.ok and v.rate == 0.0

    def test_to_dict(self):
        assert Verdict(1, 2, [{"test": "t", "message": "m"}]).to_dict() == {
            "passed": 1, "total": 2, "failures": [{"test": "t", "message": "m"}]}
