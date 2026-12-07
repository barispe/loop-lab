import re


def _parse_version(s: str):
    s = s.strip()
    if s[:1] in ("v", "V"):
        s = s[1:]
    if re.fullmatch(r"\d+(\.\d+)*", s):
        return [int(p) for p in s.split(".")]
    return None


def compare(a: str, b: str) -> int:
    """Return -1 if a < b, 0 if a == b, 1 if a > b.

    Dotted numeric version strings (e.g. "1.2.10" vs "1.2.9") are compared
    numerically, with missing components treated as zero. Anything else falls
    back to plain string comparison.
    """
    va, vb = _parse_version(a), _parse_version(b)
    if va is not None and vb is not None:
        n = max(len(va), len(vb))
        va = va + [0] * (n - len(va))
        vb = vb + [0] * (n - len(vb))
        if va < vb:
            return -1
        if va > vb:
            return 1
        return 0
    if a < b:
        return -1
    if a > b:
        return 1
    return 0
