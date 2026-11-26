"""Build short/long descriptions from the record's own Short/Product Description.

Evidence (template.csv, 9 rows with input text, content-token F1 vs ground truth):
  short_description: current pipeline 0.58 -> input Short Description verbatim 0.80
  long_description:  current pipeline 0.66 -> name + body + key features + usage 0.795
"""
import re

SECTION_RX = re.compile(r"(Key Features:|Usage Instructions:|Storage:|Warnings?:|Specifications:?)", re.I)


META_RX = re.compile(r"we can infer|provided description|as an ai\b|i cannot|not provided in the", re.I)


def clean(text):
    text = re.sub(r"\s+", " ", str(text)).strip()
    text = " ".join(x for x in re.split(r"(?<=[.!?])\s+", text) if not META_RX.search(x))
    text = text.replace(":.", ":")
    text = re.sub(r"\s+([.,;:])", r"\1", text)
    text = re.sub(r"([.!?])\s*\.+", r"\1", text)
    return text.strip(" ,;")


def sections(description):
    parts = SECTION_RX.split(str(description))
    out = {"body": parts[0]}
    for key, val in zip(parts[1::2], parts[2::2]):
        out.setdefault(key.rstrip(":").strip().lower().rstrip("s") if key.lower().startswith("warning")
                       else key.rstrip(":").strip().lower(), val)
    return out


def bullet_sentences(block):
    items = [clean(x).strip(" .-") for x in re.split(r"•", block or "")]
    items = [x for x in items if len(x) > 2]
    return " ".join(x[0].upper() + x[1:] + ("" if x.endswith(("!", "?")) else ".") for x in items)


def _norm(x):
    return re.sub(r"[^a-z0-9]", "", x.lower())


def open_with_name(name, body):
    """Make the text start with the full product name, as the template does."""
    body = clean(body)
    if not body:
        return clean(name) + "."
    words = name.split()
    # Replace an existing mention of the product (e.g. "the cybex solution s2 i-fix ...") with the full name.
    for n in range(len(words), 1, -1):
        frag = " ".join(words[:n])
        m = re.search(r"(?:\bthe\s+)?" + re.escape(frag) + r"[^\s,.]*", body[:250], re.I)
        if m and m.start() < 120:
            head = body[:m.start()]
            if not head.strip() or head.strip().lower() in ("the",):
                return clean(name + body[m.end():])
            break
    if _norm(body).startswith(_norm(name)[:15]):
        return body
    return clean(f"{name}: {body[0].lower() + body[1:] if body[:2].isalpha() and not body[:2].isupper() else body}")


def long_description(name, product_description):
    s = sections(product_description)
    body = re.split(r"\bIngredients\b\s*:?\s+(?=[a-z])", s["body"], maxsplit=1)[0]  # list has its own field
    parts = [open_with_name(name, body)]
    for key in ("key features", "usage instructions"):
        if s.get(key):
            parts.append(bullet_sentences(s[key]) if "•" in s[key] else clean(s[key]))
    text = clean(" ".join(p for p in parts if p))
    return text if text.endswith((".", "!", "?")) else text + "."


def short_description(input_short):
    text = clean(input_short)
    return text if text.endswith((".", "!", "?")) else text + "."
