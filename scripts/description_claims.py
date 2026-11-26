"""Certification-style claims stated positively in a record's own text -> product_specifications.other."""
import re

CLAIMS = [  # (regex, attribute, value) — value spelling follows existing v12 entries
    (r"\bhala+l\b", "certification", "Halaal"),
    (r"\bkosher\b", "certification", "Kosher"),
    (r"\bvegan(?:[- ]friendly)?\b", "certification", "Vegan"),
    (r"\bcruelty[- ]free\b", "certification", "Cruelty Free"),
    (r"\bdermatologically[- ]tested\b", "certification", "Dermatologically Tested"),
    (r"\bbpa[- ]free\b", "certification", "BPA Free"),
    (r"\bgluten[- ]free\b", "certification", "Gluten Free"),
    (r"\bparaben[- ]free\b|\bfree (?:from|of) parabens\b", "certification", "Paraben Free"),
    (r"(?<!non-)(?<!non )\brecyclable\b", "recyclable_packaging", "Yes"),
]
NEGATION = re.compile(r"\b(not|non|isn't|is not|never)\W+(?:\w+\W+){0,2}$", re.I)


def claims(text):
    found = []
    for rx, attr, val in CLAIMS:
        for m in re.finditer(rx, text, re.I):
            if NEGATION.search(text[max(0, m.start() - 25):m.start()]):
                continue
            found.append({"attribute": attr, "value": val})
            break
    return found


def evidence_text(short_desc, long_desc, spec_html):
    """Descriptions plus only the *unmasked* spec rows; "Key: yes" rows become the bare key."""
    parts = [str(short_desc) if isinstance(short_desc, str) else "", str(long_desc) if isinstance(long_desc, str) else ""]
    for k, v in re.findall(r"<td>(.*?)</td>\s*<td>(.*?)</td>", str(spec_html), re.I):
        v = v.strip()
        if not v or v == "[MASKED]" or v.lower() in ("no", "false", "n"):
            continue
        parts.append(k if v.lower() in ("yes", "true", "y") else f"{k}: {v}")
    return " \n ".join(parts)
