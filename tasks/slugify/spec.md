Write `slugify(text: str) -> str` for URL slugs:
- lowercase; transliterate accented and Turkish letters to ASCII (ç→c, ğ→g, ı→i, İ→i, ö→o, ş→s, ü→u, é→e, ...)
- every run of characters that are not a-z or 0-9 becomes a single "-"
- no leading or trailing "-"; an input with no usable characters returns ""
