import re
import unicodedata

# Letters with no Unicode decomposition that NFKD cannot reduce to ASCII.
# Without this table, "ı" (dotless i) is silently dropped by the ASCII encode step.
_TRANSLIT = {
    "ı": "i",
    "ø": "o",
    "Ø": "O",
    "ß": "ss",
    "æ": "ae",
    "Æ": "AE",
    "œ": "oe",
    "Œ": "OE",
    "đ": "d",
    "Đ": "D",
    "ð": "d",
    "Ð": "D",
    "ł": "l",
    "Ł": "L",
    "þ": "th",
    "Þ": "TH",
    "ŧ": "t",
    "Ŧ": "T",
}


def slugify(text: str) -> str:
    """Convert text into a URL-friendly slug.

    - Transliterates letters to ASCII, including accented letters
      (e.g. "Café" -> "cafe") and letters without a Unicode decomposition
      (e.g. Turkish "ı" -> "i", "ß" -> "ss").
    - Lowercases the result.
    - Replaces runs of non-alphanumeric characters with a single hyphen.
    - Strips leading and trailing hyphens.
    """
    if not text:
        return ""

    transliterated = "".join(_TRANSLIT.get(ch, ch) for ch in text)
    normalized = unicodedata.normalize("NFKD", transliterated)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    lowered = ascii_text.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", lowered)
    return slug.strip("-")
