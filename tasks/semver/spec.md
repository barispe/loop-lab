Write `compare(a: str, b: str) -> int` that compares two Semantic Versioning 2.0.0 strings and returns
-1 if a < b, 0 if equal precedence, 1 if a > b.

- Format: `MAJOR.MINOR.PATCH`, optionally followed by `-PRERELEASE` and/or `+BUILD`.
  MAJOR, MINOR, PATCH are non-negative integers without leading zeros (`0` is fine, `01` is not).
- PRERELEASE and BUILD are dot-separated identifiers of `[0-9A-Za-z-]`, none empty.
  Numeric prerelease identifiers must not have leading zeros.
- Precedence: compare MAJOR, MINOR, PATCH numerically. A version with a prerelease is LOWER than the
  same version without one. Prerelease identifiers are compared left to right: numeric ones
  numerically, alphanumeric ones in ASCII order, and a numeric identifier is always lower than an
  alphanumeric one; if all compared identifiers are equal, the shorter list is lower.
- BUILD metadata is ignored for precedence.
- Raise `ValueError` for any invalid version (missing parts, leading zeros, empty identifiers, a `v`
  prefix, extra parts, other characters).
