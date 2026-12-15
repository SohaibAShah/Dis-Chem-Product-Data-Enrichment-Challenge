"""Merge the text-extraction run (notebooks/dischem_text_extract.ipynb) into a clean-build row.

A value is used only if it appears word for word in the record's own name, descriptions or unmasked
specifications, and only where the row has nothing for that key.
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


def record_text(src):
    spec = spec_map(src["Specifications"])
    parts = [src["Product Name"], src["Short Description"], src["Product Description"]]
    parts += [f"{k} {v}" for k, v in spec.items()]
    return " | ".join(flat(p) for p in parts if isinstance(p, str))


def grounded_list(value, record, limit):
    value = value if isinstance(value, list) else [value]
    out, seen = [], set()
    for x in value:
        if not isinstance(x, str):
            continue
        x = re.sub(r"\s+", " ", x).strip(" ,;:•*")
        key = flat(x)
        # whole words only, inside one cell of the record
        if len(key) > 1 and key not in seen and len(x) <= limit and f" {key} " in f" {record} ":
            seen.add(key)
            out.append(x)
    return out


def merge(row, src, out):
    """Fill empty values of one row (JSON strings) in place. Returns the names of the filled keys."""
    if not isinstance(out, dict):
        return []
    record, added = record_text(src), []
    group = src["category_group"]

    cell = json.loads(row["ingredient_information"])
    if not cell:
        found = [x for x in grounded_list(out.get("ingredients"), record, 120) if not GENERIC_ITEM.search(x)]
        if found and flat(" ".join(found)) != flat(src["Product Name"]):
            row["ingredient_information"] = json.dumps(found[:60], ensure_ascii=False)
            added.append("ingredients")

    if not json.loads(row["storage_instructions"]):
        found = [x for x in grounded_list(out.get("storage"), record, 200)
                 if re.search(r"stor|keep|refrigerat|cool|dry|sunlight|freez|temperature|°", x, re.I)
                 and not re.search(r"reach of|children|\bwash|air dry", x, re.I)]
        if found:
            row["storage_instructions"] = json.dumps(found, ensure_ascii=False)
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
    kind = grounded_list(out.get("packaging_type"), record, 20)
    if not specs["packaging_type"] and len(kind) == 1 and kind[0].lower() in PACKAGING:
        specs["packaging_type"] = kind[0]
        added.append("packaging_type")
    materials = [x for x in grounded_list(out.get("packaging_material"), record, 30) if MATERIAL.search(x)]
    if not specs["packaging_material"] and materials and specs["packaging_type"]:
        specs["packaging_material"] = materials[:3]
        added.append("packaging_material")
    used = {flat(o["value"]) for o in specs["other"]}
    attributes = out.get("attributes") if isinstance(out.get("attributes"), list) else []
    for o in attributes[:10]:
        if not isinstance(o, dict):
            continue
        name = re.sub(r"[^a-z0-9]+", "_", str(o.get("attribute", "")).lower()).strip("_")
        value = grounded_list(o.get("value"), record, 80)
        if name == "age_suitability" and value and not AGE.search(value[0]):
            continue
        if name and value and not SKIP_ATTRIBUTES.search(name) and flat(value[0]) not in used:
            used.add(flat(value[0]))
            specs["other"].append({"attribute": name, "value": value[0]})
            added.append("attribute")
    row["product_specifications"] = json.dumps(specs, ensure_ascii=False)
    return added
