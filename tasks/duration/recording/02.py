import re

UNITS = {"h": 3600, "m": 60, "s": 1}

def parse_duration(text):
    parts = re.findall(r"(\d+)\s*([hms])", text)
    total = sum(int(a) * UNITS[u] for a, u in parts)
    if total == 0:
        raise ValueError("empty duration")
    return total
