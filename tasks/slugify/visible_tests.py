from _harness import eq
from solution import slugify

def test_basic(): eq(slugify("Hello World"), "hello-world")
def test_punctuation(): eq(slugify("Hello, World!"), "hello-world")
def test_trim(): eq(slugify("  spaced out  "), "spaced-out")
def test_turkish(): eq(slugify("Çalışma Şekli"), "calisma-sekli")
def test_digits(): eq(slugify("Top 10 Tips"), "top-10-tips")
