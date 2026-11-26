"""V16 text-field rules, layered on text_from_source.py (v14).

online_name: start from the input Product Name (the template ground truth keeps it almost
verbatim: 10/14 identical, the rest are casing, "3-In-1" -> "3-in-1", accents, +size).
A previously predicted name is kept only when it adds nothing the record does not support.

short_description: the input Short Description is capped at 400 characters, so 192/681 test
rows end mid-word. Complete the cut sentence from the Product Description when it carries the
same text, otherwise drop the fragment; cut inline "Specifications ..." spill-over and "*" marks.

long_description: v14 rules, but a bare "Specifications" (no colon) introduces usage text,
not a spec list, so keep it as body text instead of dropping it.
"""
import difflib
import re
import unicodedata

from text_from_source import SECTION_RX, bullet_sentences, clean, open_with_name, sections

# ---------------------------------------------------------------- online_name

UNIT_RX = re.compile(r"^(\d+(?:[.,]\d+)?)(ML|L|G|KG|MG|CM|MM|M|S)$", re.I)
KEEP_UPPER = {"EDP", "EDT", "SPF", "UV", "USN", "NPL", "BB", "CC", "DKNY", "CK", "UTI", "GHD", "BCAA", "EAA",
              "CLA", "MCT", "XL", "XXL", "XS", "DHA", "HMB", "ZMA", "AHA", "BHA", "PHA", "OPI", "DJ", "ABC"}


def _ascii(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


def _fix_caps(word):
    """Title-case a shouty word; keep acronyms and units readable."""
    core = re.sub(r"[^A-Za-z]", "", word)
    if len(core) < 2 or not core.isupper():
        return word
    m = UNIT_RX.match(word)
    if m:
        return m.group(1) + m.group(2).lower()
    if core in KEEP_UPPER:
        return word
    return word[0] + word[1:].lower() if word[0].isalpha() else word.lower()


def normalise_name(name):
    name = re.sub(r"\s+", " ", str(name)).strip()
    words = name.split()
    upper_share = sum(w.isupper() for w in words if re.search(r"[A-Za-z]{2}", w)) / max(1, len(words))
    if upper_share >= 0.6:  # whole name shouted: title-case it
        words = [_fix_caps(w) for w in words]
    else:  # fix only shouted brand-like words of 4+ letters (e.g. PURITY, NIVEA)
        words = [_fix_caps(w) if len(re.sub(r"[^A-Za-z]", "", w)) >= 4 and w.isupper()
                 and w not in KEEP_UPPER else w for w in words]
    out = " ".join(words)
    out = re.sub(r"\b(\d+)-In-(\d+)\b", r"\1-in-\2", out)
    return out


EXPANSIONS = {"edp": "eau de parfum", "edt": "eau de toilette", "sz": "size", "pc": "piece", "pcs": "pieces",
              "f/price": "fisher price", "powd": "powder", "crm": "cream", "inf": "infant", "h/twl": "hooded towel"}
FREE_TOKENS = {"eau", "de", "parfum", "toilette", "size", "pack", "piece", "pieces", "and", "with", "the",
               "s", "x", "in", "ml", "g", "kg", "l", "cm", "mm", "months", "month"}


def _toks(s):
    s = _ascii(str(s)).lower()
    for k, v in EXPANSIONS.items():
        s = re.sub(r"(?<![a-z])" + re.escape(k) + r"(?![a-z])", v, s)
    s = re.sub(r"(\d)([a-z])", r"\1 \2", s)
    s = re.sub(r"(\d),(\d)", r"\1.\2", s)
    return re.findall(r"[a-z]+|\d+(?:\.\d+)?", s)


def _close(tok, pool):
    return tok in pool or (len(tok) >= 4 and difflib.get_close_matches(tok, pool, n=1, cutoff=0.8))


def supported_rewrite(input_name, predicted):
    """True when `predicted` only re-cases, re-orders, expands or spell-fixes the input name."""
    a, b = _toks(input_name), _toks(predicted)
    if not b or len(b) > len(a) + 3:
        return False
    if len(b) != len(set(b)) and len(a) == len(set(a)):  # introduced a duplicated word ("Groovy Groovy")
        return False
    added = [t for t in b if t not in FREE_TOKENS and not _close(t, a)]
    dropped = [t for t in a if t not in FREE_TOKENS and not _close(t, b)]
    return not added and not dropped


def online_name(input_name, predicted=None, brand=None):
    if isinstance(predicted, str) and predicted.strip() and supported_rewrite(input_name, predicted):
        return predicted.strip()
    name = normalise_name(input_name)
    if isinstance(brand, str) and brand.strip():  # "Nûby" -> "Nuby" when the brand field spells it so
        ascii_brand = {_ascii(w).lower(): w for w in brand.split() if w.isascii()}
        name = " ".join(ascii_brand.get(_ascii(w).lower(), w) if not w.isascii() else w for w in name.split())
    return name


# ---------------------------------------------------------- short_description

SENT_END = re.compile(r"[.!?](?=\s|$)")
# Section headers only: capitalised, and (except "Specifications") followed by a colon.
SD_CUT_RX = re.compile(r"\s*\b(?:Specifications\b|(?:Key Features|Usage Instructions|Storage|Warnings?|Ingredients)\s*:)"
                       r".*$", re.S)


def _flat(s):
    return re.sub(r"\s+", " ", str(s)).strip()


def short_description(input_short, product_description=None):
    text = _flat(input_short)
    text = re.sub(r"\s*\*+\s*", " ", text).strip()
    cut = SD_CUT_RX.search(text)
    if cut and cut.start() > 40:
        text = text[:cut.start()].rstrip(" ,;:")
    # Only the 400-character cap cuts text; a shorter unpunctuated tail is a footnote, keep it.
    if len(_flat(input_short)) >= 375 and not re.search(r"[.!?)]$", text):
        ends = list(SENT_END.finditer(text))
        tail_start = ends[-1].end() if ends else 0
        tail = text[tail_start:].strip()
        completed = None
        if product_description and len(tail) >= 15:
            pdesc = _flat(product_description)
            i = pdesc.lower().find(tail.lower())
            if i >= 0:
                m = SENT_END.search(pdesc, i + len(tail))
                rest = pdesc[i + len(tail):m.end()] if m else ""
                if m and len(rest) < 300 and not SECTION_RX.search(rest):
                    completed = text[:tail_start] + (" " if tail_start else "") + tail + rest
        if completed:
            text = completed.strip()
        elif ends and tail_start >= 60:
            text = text[:tail_start].strip()
    return clean(text) if re.search(r"[.!?]$", clean(text)) else clean(text).rstrip(" ,;:") + "."


# ----------------------------------------------------------- long_description

def long_description(name, product_description):
    desc = re.sub(r"\bSpecifications\b(?!\s*:)\s*,?", " ", str(product_description))
    s = sections(desc)
    body = re.split(r"\bIngredients\b\s*:?\s+(?=[a-z])", s["body"], maxsplit=1)[0]
    parts = [open_with_name(name, body)]
    seen = set(_content(parts[0]))
    for key in ("key features", "usage instructions"):
        if not s.get(key):
            continue
        items = [s[key]] if "•" not in s[key] else [x for x in s[key].split("•") if len(clean(x).strip(" .-")) > 2]
        keep = []
        for item in items:  # drop bullets that only repeat what is already said (template LD F1 +0.011)
            words = set(_content(item))
            if words and len(words & seen) / len(words) >= 0.7:
                continue
            keep.append(item)
            seen |= words
        if keep:
            parts.append(bullet_sentences("•".join([""] + keep)) if "•" in s[key] else clean(keep[0]))
    text = clean(" ".join(p for p in parts if p))
    return text if text.endswith((".", "!", "?")) else text + "."


STOP = set("a an the and or of to in for with is are it its this that on by as be from at your you can".split())


def _content(text):
    return [w for w in re.findall(r"[a-z0-9]+", str(text).lower()) if w not in STOP]


# ------------------------------------------------- same product, other size

QTY_RX = re.compile(r"\d+(?:[.,]\d+)?\s*(?:ml|g|kg|l|'s|s|pack|capsules|tablets|x\s*\d+(?:[.,]\d+)?\s*(?:ml|g))\b", re.I)


def _size_free(name):
    return " ".join(re.findall(r"[a-z0-9']+", QTY_RX.sub("", str(name).lower())))


def size_twin_index(catalogue):
    """Map size-free name -> catalogue row, for catalogue rows that carry text."""
    rows = catalogue.dropna(subset=["Short Description", "Product Description"])
    return {_size_free(r["Product Name"]): r for _, r in rows.iterrows()}


def from_size_twin(name, input_name, twin):
    """Short/long description of the same product in another size, with the size swapped."""
    ours, theirs = QTY_RX.findall(input_name), QTY_RX.findall(twin["Product Name"])

    def swap(text):
        text = str(text)
        if len(ours) == 1 and len(theirs) == 1:
            text = re.sub(re.escape(theirs[0]), ours[0], text, flags=re.I)
        # serving counts and other numbers tied to the pack size no longer hold
        return " ".join(x for x in re.split(r"(?<=[.!?])\s+", text) if not re.search(r"\d+\s*servings?\b", x, re.I))

    return short_description(swap(twin["Short Description"]), swap(twin["Product Description"])), \
        long_description(name, swap(twin["Product Description"]))
