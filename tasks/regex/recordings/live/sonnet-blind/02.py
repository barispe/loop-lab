import re


def match(pattern: str, text: str) -> bool:
    """Regex-style matching: '.' matches any single character, '*', '+', '?'
    are quantifiers, '[...]' is a character class, and the whole text
    must match the pattern."""
    try:
        return re.fullmatch(pattern, text) is not None
    except re.error:
        return False
