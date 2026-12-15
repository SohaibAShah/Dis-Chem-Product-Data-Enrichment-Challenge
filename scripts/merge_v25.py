"""V25 merge: merge_extract.py with looser, still record-bound, matching.

A value is used only if all its words are in one sentence or specification row of the record
(ignoring case, punctuation, plural "s" and the space between a number and its unit). Storage lines
keep their text when a child-safety clause can be cut off, and ingredient and storage lists add to
what the row already has.
"""
import json
import re

from build_v10 import spec_map
from build_v17 import AREAS, BODY

PACKAGING = {"bottle", "jar", "tube", "box", "pouch", "bag", "can", "blister", "blister pack", "sachet", "tub",
             "spray", "pump", "tin", "carton", "packet"}
GENERIC_ITEM = re.compile(r"^(natural |active |quality |premium )?ingredients?$|\bfree\b|^formula$", re.I)
VARIANT_KEYS = (("shade", "shade"), ("flavour", "flavour"), ("fragrance", "fragrance"), ("variant_other", "other"))
SKIP_ATTRIBUTES = re.compile(r"weight|height|width|depth|dimension|pack_size|brand|product_name|category|ingredient|storage|"
                             r"specification|serving_size|volume|packaging_type|quantity|^size$|^capacity$")
MATERIAL = re.compile(r"plastic|glass|paper|card|carton|alumini?um|foil|\bwood|silicone|metal|steel|polyprop|\bpcr\b|\bpet\b", re.I)
SIZE_ONLY = re.compile(r"(\d+([.,]\d+)?\s*(ml|g|gr|kg|l|mg|'?s|pack|pieces?|capsules|tablets|x)\s*)+", re.I)
AGE = re.compile(r"\d|newborn|infant|baby|babies|toddler|child|kid|adult|teen", re.I)


def flat(s):
    return " ".join(re.findall(r"[^\W_]+", str(s).lower()))


STOP = {"a", "an", "the", "and", "or", "of", "in", "to", "for", "with", "on", "at", "by", "from", "is", "are"}
SAFETY = re.compile(r"(?:[,;]|\band\b)?\s*(?:\b(?:keep|store(?: all medicines)?)\s+)?(?:\bsafely\s+)?"
                    r"\bout of (?:the )?(?:sight and )?reach of[^.;]*", re.I)


def split_words(s):
    s = re.sub(r"(?<=\d)(?=[^\W\d_])|(?<=[^\W\d_])(?=\d)", " ", str(s).lower())
    return [w[:-1] if len(w) > 3 and w.endswith("s") else w for w in re.findall(r"[^\W_]+", s)]


class Record(list):
    """Word sets per sentence, plus the same sentences as normalised text for exact matching."""
    def __init__(self, parts):
        parts = [split_words(p) for p in parts]
        super().__init__(set(p) for p in parts)
        self.text = [" ".join(p) for p in parts]


def record_text(src):
    """Word sets, one per sentence or specification row of the record."""
    spec = spec_map(src["Specifications"])
    parts = [src["Product Name"]] + [f"{k} {v}" for k, v in spec.items()]
    for p in (src["Short Description"], src["Product Description"]):
        if isinstance(p, str):
            parts += re.split(r"(?<=[.!?])\s+|\n|•", p)
    return Record(p for p in parts if isinstance(p, str))


def grounded_list(value, record, limit, exact=False):
    value = value if isinstance(value, list) else [value]
    out, seen = [], set()
    for x in value:
        if not isinstance(x, str):
            continue
        x = re.sub(r"\s+", " ", x).strip(" ,;:•*")
        key = flat(x)
        need = [w for w in split_words(x) if w not in STOP]
        near = " ".join(split_words(x))
        found = f" {near} " in f" {' '.join(record.text)} " or (not exact and any(set(need) <= c for c in record))
        if len(key) > 1 and need and key not in seen and len(x) <= limit and found:
            seen.add(key)
            out.append(x)
    return out


def storage_line(x):
    """The storage part of a line; empty for washing or child-safety text."""
    if not isinstance(x, str):
        return ""
    x = SAFETY.sub("", x).strip(" ,;.")
    ok = (re.search(r"stor|keep|refrigerat|cool|dry|sunlight|fr[eo]+z|temperature|heat|flame|°|tightly (?:closed|sealed)", x, re.I)
          and not re.search(r"children|\bwash|air dry|tumble|\biron", x, re.I))
    return f"{x}." if ok else ""


def merge(row, src, out):
    """Fill empty values of one row (JSON strings) in place. Returns the names of the filled keys."""
    if not isinstance(out, dict):
        return []
    record, added = record_text(src), []
    group = src["category_group"]

    cell = json.loads(row["ingredient_information"])
    found = [x for x in grounded_list(out.get("ingredients"), record, 120) if not GENERIC_ITEM.search(x)]
    have = " | ".join(flat(x) for x in cell)
    found = [x for x in found if flat(x) not in have]
    if found and flat(" ".join(found)) != flat(src["Product Name"]):
        row["ingredient_information"] = json.dumps((cell + found)[:60], ensure_ascii=False)
        added.append("ingredients")

    cell = json.loads(row["storage_instructions"])
    lines = out.get("storage") if isinstance(out.get("storage"), list) else [out.get("storage")]
    found = [y for x in grounded_list(lines, record, 250) if (y := storage_line(x))]
    have = " | ".join(flat(x) for x in cell)
    found = [x for x in found if flat(x) not in have and not any(flat(c) in flat(x) for c in cell)]
    if found:
        row["storage_instructions"] = json.dumps(cell + found, ensure_ascii=False)
        added.append("storage")

    variants = json.loads(row["variant_attributes"])
    for source, key in VARIANT_KEYS:
        found = grounded_list(out.get(source), record, 40)
        used = {flat(v) for values in variants.values() for v in values}
        found = [x for x in found if flat(x) not in used and flat(x) != flat(src["T_BRAND"])
                 and not SIZE_ONLY.fullmatch(x)]
        if not variants.get(key) and 0 < len(found) <= 3:
            variants[key] = found
            added.append(key)
    row["variant_attributes"] = json.dumps(variants, ensure_ascii=False)

    specs = json.loads(row["product_specifications"])
    areas = grounded_list(out.get("application_area"), record, 30)
    areas = [x for x in areas if set(flat(x).split()) & set(AREAS)]  # body parts only
    if not specs["application_area"] and areas and group in BODY:
        specs["application_area"] = areas[:3]
        added.append("application_area")
    kind = grounded_list(out.get("packaging_type"), record, 20, exact=True)
    if not specs["packaging_type"] and len(kind) == 1 and kind[0].lower() in PACKAGING:
        specs["packaging_type"] = kind[0]
        added.append("packaging_type")
    materials = [x for x in grounded_list(out.get("packaging_material"), record, 30) if MATERIAL.search(x)]
    if not specs["packaging_material"] and materials:
        specs["packaging_material"] = materials[:3]
        added.append("packaging_material")
    used = {flat(o["value"]) for o in specs["other"]}
    attributes = out.get("attributes") if isinstance(out.get("attributes"), list) else []
    for o in attributes[:10]:
        if not isinstance(o, dict):
            continue
        name = re.sub(r"[^a-z0-9]+", "_", str(o.get("attribute", "")).lower()).strip("_")
        value = grounded_list(o.get("value"), record, 80, exact=True)
        if name == "age_suitability" and value and not AGE.search(value[0]):
            continue
        if name and value and not SKIP_ATTRIBUTES.search(name) and flat(value[0]) not in used:
            used.add(flat(value[0]))
            specs["other"].append({"attribute": name, "value": value[0]})
            added.append("attribute")
    row["product_specifications"] = json.dumps(specs, ensure_ascii=False)
    return added
