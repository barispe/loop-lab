import re
import unicodedata

# Characters that NFKD decomposition does not turn into ASCII, plus
# Turkish letters, which need explicit mapping (notably dotless ı).
_EXPLICIT = {
    "ç": "c",
    "ğ": "g",
    "ı": "i",
    "İ": "i",
    "ö": "o",
    "ş": "s",
    "ü": "u",
    "ß": "ss",
    "æ": "ae",
    "œ": "oe",
    "ø": "o",
    "đ": "d",
    "ð": "d",
    "ł": "l",
    "þ": "th",
}

_NON_ALNUM = re.compile(r"[^a-z0-9]+")


def _transliterate_char(ch: str) -> str:
    mapped = _EXPLICIT.get(ch)
    if mapped is not None:
        return mapped
    # Decompose accented letters (é -> e + combining acute) and keep only ASCII.
    decomposed = unicodedata.normalize("NFKD", ch)
    return "".join(c for c in decomposed if ord(c) < 128)


def slugify(text: str) -> str:
    lowered = text.lower()
    transliterated = "".join(_transliterate_char(ch) for ch in lowered).lower()
    slug = _NON_ALNUM.sub("-", transliterated)
    return slug.strip("-")
