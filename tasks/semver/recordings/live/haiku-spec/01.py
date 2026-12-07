import re

_NUM = r"(?:0|[1-9][0-9]*)"
_PRE_ID = r"(?:0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*)"
_BUILD_ID = r"[0-9A-Za-z-]+"

_SEMVER_RE = re.compile(
    rf"({_NUM})\.({_NUM})\.({_NUM})"
    rf"(?:-({_PRE_ID}(?:\.{_PRE_ID})*))?"
    rf"(?:\+({_BUILD_ID}(?:\.{_BUILD_ID})*))?"
)


def _parse(version):
    if not isinstance(version, str):
        raise ValueError(f"invalid semantic version: {version!r}")
    m = _SEMVER_RE.fullmatch(version)
    if m is None:
        raise ValueError(f"invalid semantic version: {version!r}")

    major, minor, patch = int(m.group(1)), int(m.group(2)), int(m.group(3))

    pre_key = (1, ())  # no prerelease: higher than any prerelease
    if m.group(4) is not None:
        idents = []
        for ident in m.group(4).split("."):
            if ident.isdigit():
                idents.append((0, int(ident)))  # numeric: lower than alphanumeric
            else:
                idents.append((1, ident))  # ASCII order via str comparison
        pre_key = (0, tuple(idents))  # tuple comparison: shorter prefix is lower

    return (major, minor, patch, pre_key)


def compare(a: str, b: str) -> int:
    ka = _parse(a)
    kb = _parse(b)
    if ka < kb:
        return -1
    if ka > kb:
        return 1
    return 0
