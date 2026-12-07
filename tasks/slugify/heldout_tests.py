from _harness import eq
from solution import slugify

def test_dotted_capital_i(): eq(slugify("İstanbul"), "istanbul")
def test_soft_g_and_u(): eq(slugify("Güneş Doğuyor"), "gunes-doguyor")
def test_french(): eq(slugify("Café crème"), "cafe-creme")
def test_symbols_only(): eq(slugify("!!!"), "")
def test_separator_runs(): eq(slugify("a -- b__c"), "a-b-c")
