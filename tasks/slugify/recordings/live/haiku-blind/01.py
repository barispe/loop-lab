import re
import unicodedata


def slugify(text: str) -> str:
    """Convert text into a URL-friendly slug.

    - Normalizes Unicode and strips accents (e.g. "Café" -> "cafe").
    - Lowercases the result.
    - Replaces runs of non-alphanumeric characters with a single hyphen.
    - Strips leading and trailing hyphens.
    """
    if not text:
        return ""

    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    lowered = ascii_text.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", lowered)
    return slug.strip("-")
