"""Make storage_instructions carry every sentence of the record's own "Storage:" section."""
import difflib
import re

SECTION_RX = re.compile(r"Storage:\s*(.+?)(?=\n\s*\n|Warnings?:|Usage Instructions:|Key Features:|$)", re.I | re.S)
STORAGE_WORDS = re.compile(r"\b(stor|keep|refrigerat|chill|freez|frozen|seal|protect|°|degrees|opened|unopened|use within|"
                           r"close|tightly|airtight|container|temperature|sunlight|heat|moisture|dry place)", re.I)


def norm(x):
    return re.sub(r"[^a-z0-9]", "", x.lower())


def source_sentences(text):
    m = SECTION_RX.search(text)
    if not m:
        return []
    body = re.sub(r"\s+", " ", m.group(1)).strip()
    parts = re.split(r"(?<=[.!])\s+(?=[A-Za-z])", body)
    out = []
    for p in parts:
        p = p.strip(" •")
        if len(p) < 4 or not STORAGE_WORDS.search(p):
            continue
        p = p[0].upper() + p[1:]
        out.append(p if p.endswith((".", "!")) else p + ".")
    return out


def merge(current, text):
    """Existing items first, then any source sentence not already covered."""
    src = source_sentences(text)
    have = norm(" ".join(current))
    def covered(s):
        ns = norm(s).replace("degreesc", "c")
        return ns in have or any(
            difflib.SequenceMatcher(None, ns, norm(c).replace("degreesc", "c")).ratio() > 0.75 for c in current)
    added = [s for s in src if not covered(s)]
    return current + added, added
