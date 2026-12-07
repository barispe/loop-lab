from _harness import eq, raises
from solution import compare

def test_numeric_not_lexical(): eq(compare("1.10.0", "1.9.0"), 1, "1.10.0 > 1.9.0")
def test_prerelease_lower(): eq(compare("1.0.0-alpha", "1.0.0"), -1, "1.0.0-alpha < 1.0.0")
def test_pre_alpha_vs_alpha1(): eq(compare("1.0.0-alpha", "1.0.0-alpha.1"), -1, "alpha < alpha.1")
def test_pre_numeric_vs_alnum(): eq(compare("1.0.0-alpha.1", "1.0.0-alpha.beta"), -1, "alpha.1 < alpha.beta")
def test_pre_numeric_order(): eq(compare("1.0.0-beta.2", "1.0.0-beta.11"), -1, "beta.2 < beta.11")
def test_pre_rc(): eq(compare("1.0.0-beta.11", "1.0.0-rc.1"), -1, "beta.11 < rc.1")
def test_pre_ascii(): eq(compare("1.0.0-Beta", "1.0.0-alpha"), -1, "Beta < alpha (ASCII)")
def test_build_ignored(): eq(compare("1.0.0+build.1", "1.0.0+build.2"), 0, "build ignored")
def test_build_and_pre(): eq(compare("1.0.0-rc.1+x", "1.0.0-rc.1"), 0, "pre+build vs pre")
def test_hyphen_ident(): eq(compare("1.0.0-x-y", "1.0.0-x"), 1, "x-y > x")
def test_bad_leading_zero(): raises(ValueError, compare, "01.0.0", "1.0.0", label="01.0.0")
def test_bad_pre_leading_zero(): raises(ValueError, compare, "1.0.0-01", "1.0.0", label="1.0.0-01")
def test_bad_missing(): raises(ValueError, compare, "1.0", "1.0.0", label="1.0")
def test_bad_v_prefix(): raises(ValueError, compare, "v1.0.0", "1.0.0", label="v1.0.0")
def test_bad_empty_ident(): raises(ValueError, compare, "1.0.0-alpha..1", "1.0.0", label="alpha..1")
def test_bad_extra(): raises(ValueError, compare, "1.0.0.0", "1.0.0", label="1.0.0.0")
