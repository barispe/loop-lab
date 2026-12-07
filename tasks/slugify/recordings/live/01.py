import re
import unicodedata

_TRANSLIT = {
    "ç": "c", "Ç": "c",
    "ğ": "g", "Ğ": "g",
    "ı": "i", "İ": "i",
    "ö": "o", "Ö": "o",
    "ş": "s", "Ş": "s",
    "ü": "u", "Ü": "u",
    "ß": "ss",
    "æ": "ae", "Æ": "ae",
    "œ": "oe", "Œ": "oe",
    "ø": "o", "Ø": "o",
    "đ": "d", "Đ": "d",
    "ð": "d", "Ð": "d",
    "ł": "l", "Ł": "l",
    "þ": "th", "Þ": "th",
}


def slugify(text: str) -> str:
    if not text:
        return ""
    # Map special characters first (before lowercasing, so İ doesn't become i + dot oddly)
    mapped = "".join(_TRANSLIT.get(ch, ch) for ch in text)
    # Decompose accents and drop combining marks
    normalized = unicodedata.normalize("NFKD", mapped)
    stripped = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    lowered = stripped.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", lowered)
    return slug.strip("-")
