"""V17: v16 plus facts read from the official pack images (notebooks/dischem_vlm_fast.ipynb).

Only the structured fields change, and only where v16 has nothing (the default storage line counts
as nothing). Each reading is filtered, because the vision model files marketing text as ingredients,
guesses colours from photos and sometimes reads a different size from the one in the product name.

Usage: python3 scripts/build_v17.py            # writes the submission
       python3 scripts/build_v17.py --show 20  # also print sample additions
"""
import argparse
import json
import random
import re
import sys
from collections import Counter

import pandas as pd

sys.path.append(".")
from src.validator import validate_submission_df

BASE = "submissions/submission_v16_text_fields_crlf_bom.csv"
OUT = "submissions/submission_v17_image_facts_crlf_bom.csv"
READINGS = "cache/vlm_test_qwen7b_v2.jsonl"
DEFAULT_STORAGE = ["Store in a cool, dry place."]

FOOD = {"NUTRITION CATEGORY", "VITAMINS / HERBAL", "BABY FOOD AND FEEDING", "SPORTS RELATED", "BABY HEALTH"}
BODY = {"BEAUTY", "COSMETICS", "PERSONAL CARE", "HAIR SALON PROFESSIONAL", "BABY HYGIENE", "MATERNITY",
        "PERFUMERY", "BEAUTY EXPENSE", "BEAUTY SALON EXPENSE", "BABY HEALTH"}
SCENTED = BODY | {"HOME SCENTS", "DIAPERS AND WIPES", "BABY FMCG"}
CONSUMABLE = FOOD | SCENTED
SHADED = {"BEAUTY", "COSMETICS", "HAIR SALON PROFESSIONAL", "BABY HARDWARE", "BABY CLOTHING", "BABY TOYS",
          "BABY HOME AND SAFETY"}

UNITS = {"g": "g", "gr": "g", "gram": "g", "grams": "g", "kg": "kg", "ml": "ml", "l": "l", "lt": "l", "litre": "l"}
PACK_UNIT = {"g": "gram (g)", "kg": "kilogram (kg)", "ml": "millilitre (ml)", "l": "litre (l)"}
BASE_FACTOR = {"g": ("mass", 1), "kg": ("mass", 1000), "ml": ("vol", 1), "l": ("vol", 1000)}
SIZE_RX = re.compile(r"(\d+(?:[.,]\d+)?)\s*(kg|grams?|gr|g|ml|litre|lt|l)(?![a-z])", re.I)
PACKAGING = {"bottle", "jar", "tube", "box", "pouch", "bag", "can", "blister"}
MATERIALS = {"plastic": "Plastic", "glass": "Glass", "paper": "Paper", "cardboard": "Cardboard",
             "paperboard": "Paperboard", "foil": "Foil", "aluminium": "Aluminium", "aluminum": "Aluminium"}
AREAS = {"face": "Face", "facial": "Face", "body": "Body", "eye": "Eyes", "eyes": "Eyes", "lip": "Lips",
         "lips": "Lips", "hair": "Hair", "hand": "Hands", "hands": "Hands", "foot": "Feet", "feet": "Feet",
         "skin": "Skin", "nail": "Nails", "nails": "Nails", "cheek": "Cheeks", "cheeks": "Cheeks",
         "scalp": "Scalp", "neck": "Neck", "intimate": "Intimate", "ear": "Ears", "forehead": "Forehead"}
STORE_RX = re.compile(r"\b(store[ds]?|storage|refrigerat\w*|cool|dry place|sunlight|freez\w*|room temperature|below \d+)", re.I)
NOT_STORE_RX = re.compile(r"reach|children|consume once", re.I)
MARKETING_RX = re.compile(r"%\s*natural|natural origin|ingredients?\b|^with |free from|\bfree$|formula\b|"
                          r"per serving|^new\b|^plus |\btested$|^sena?z|teabags|^cut from|^made |^\d+(?:[.,:]\d+)*\s*(?:mg|mcg|g|kj)?\b(?!-)", re.I)
CLAIMS = [  # (pattern, attribute, value)
    (r"\bvegan\b", "certification", "Vegan"), (r"vegetarian", "certification", "Vegetarian"),
    (r"\bhalaa?l\b", "certification", "Halaal"), (r"\bkosher\b", "certification", "Kosher"),
    (r"gluten[ -]?free", "certification", "Gluten Free"), (r"sugar[ -]?free", "certification", "Sugar Free"),
    (r"lactose[ -]?free", "certification", "Lactose Free"), (r"paraben[ -]?free|free (?:of|from) parabens", "certification", "Paraben Free"),
    (r"alcohol[ -]?free", "certification", "Alcohol Free"), (r"\bbpa[ -]?free", "certification", "BPA Free"),
    (r"hypo[ -]?allergenic", "certification", "Hypoallergenic"),
    (r"dermatologically[ -]tested|dermatologist[ -]tested", "certification", "Dermatologically Tested"),
    (r"cruelty[ -]?free", "certification", "Cruelty Free"), (r"non[ -]?gmo|gmo[ -]?free", "certification", "Non-GMO"),
    (r"non[ -]?irradiated", "certification", "Non-Irradiated"),
]


def words(s):
    return set(re.findall(r"[a-z0-9]+", str(s).lower()))


def as_list(v):
    if v in (None, "", {}):
        return []
    v = v if isinstance(v, list) else [v]
    return [re.sub(r"\s+", " ", x).strip(" .*,;") for x in v if isinstance(x, str) and x.strip(" .*,;")]


def unique(items):
    seen, out = set(), []
    for x in items:
        if x.lower() not in seen:
            seen.add(x.lower())
            out.append(x)
    return out


def sentence_case(s):
    s = s.capitalize() if s.isupper() else s[:1].upper() + s[1:]
    return re.sub(r"°\s*c\b", "°C", s)


def split_commas(s):
    """Split a whole ingredient list given as one string, keeping bracketed sub-lists together."""
    parts, depth, cur = [], 0, ""
    for i, c in enumerate(s):
        depth += c in "(["
        depth -= c in ")]"
        # "1,2-Hexanediol" is one name: do not split between two digits
        between_digits = cur[-1:].isdigit() and s[i + 1:i + 2].isdigit()
        if c == "," and depth <= 0 and not between_digits:
            parts.append(cur)
            cur = ""
        else:
            cur += c
    return [p.strip(" .*") for p in parts + [cur] if p.strip(" .*")]


def ingredients(o, name):
    raw = as_list(o.get("ingredients"))
    if len(raw) > 60 or (len(raw) > 8 and len(unique(raw)) < 0.7 * len(raw)):  # repetition loop
        return []
    items = [p for x in raw for p in (split_commas(x) if x.count(",") >= 2 else [x])]
    items = [sentence_case(x) for x in unique(items) if len(x) <= 120 and not MARKETING_RX.search(x)]
    # a "list" made only of words from the product name was read off the front of the pack
    if not items or words(" ".join(items)) <= words(name):
        return []
    return items[:40]


def storage(o):
    return unique([sentence_case(x) + "." for x in as_list(o.get("storage"))
                   if STORE_RX.search(x) and not NOT_STORE_RX.search(x) and len(x) <= 160])


def sizes(text):
    out = []
    for num, unit in SIZE_RX.findall(str(text)):
        u = UNITS[unit.lower()]
        out.append((float(num.replace(",", ".")), u))
    return out


def net_size(o, name):
    """(number, unit) printed on the pack, unless it is a multipack or contradicts the name."""
    nw = o.get("net_weight")
    if not isinstance(nw, dict):
        return None
    text = f"{nw.get('value', '')} {nw.get('unit', '')}"
    if re.search(r"\d\s*[x×]\s*\d|\bx\b", text, re.I) or re.search(r"\d\s*[x×]\s*\d", name, re.I):
        return None
    found = sizes(text)
    if not found:
        return None
    num, unit = found[0]
    kind, factor = BASE_FACTOR[unit]
    in_name = [(BASE_FACTOR[u][0], n * BASE_FACTOR[u][1]) for n, u in sizes(name)]
    same_kind = [n for k, n in in_name if k == kind]
    if same_kind and not any(abs(n - num * factor) <= 0.02 * n for n in same_kind):
        return None
    return num, unit


def number(x):
    return str(int(x)) if x == int(x) else str(x)


def variants(o, name, source_text, group, brand):
    found = {}
    brand_words = words(brand)
    oral = bool(re.search(r"tooth|mouth|\blips?\b|oral", name, re.I))
    flavoured = FOOD | ({group} if oral else set())
    for key, groups in (("flavour", flavoured), ("fragrance", SCENTED), ("shade", SHADED)):
        vals = []
        for x in as_list(o.get(key)):
            if len(x) > 40 or words(x) <= brand_words:
                continue
            in_text = words(x) <= words(name + " " + source_text)
            # colours are often guessed from the photo, so a shade must also appear in the record's text
            if (key == "shade" and not in_text) or group not in groups:
                continue
            vals.append(x.title() if x.isupper() or x.islower() else x)
        if 0 < len(vals) <= 3:
            found[key] = unique(vals)
    if "shade" in found and words(" ".join(found["shade"])) <= {"light", "rich", "natural"}:
        del found["shade"]  # these describe texture, not colour
    return found


def add_specs(specs, o, name, group):
    added = []
    size = net_size(o, name)
    if size and not specs["pack_size"].get("value"):
        specs["pack_size"] = {"value": number(size[0]), "unit": PACK_UNIT[size[1]]}
        added.append("pack_size")
    kinds = [x.lower() for x in as_list(o.get("packaging_type"))]
    if not specs["packaging_type"] and len(kinds) == 1 and kinds[0] in PACKAGING:
        specs["packaging_type"] = kinds[0].title()
        added.append("packaging_type")
    mats = unique([MATERIALS[x.lower()] for x in as_list(o.get("packaging_material")) if x.lower() in MATERIALS])
    if mats and not specs["packaging_material"]:
        specs["packaging_material"] = mats
        added.append("packaging_material")
    if group in BODY and not specs["application_area"]:
        areas = unique([AREAS[w] for x in as_list(o.get("application_area"))
                        for w in re.findall(r"[a-z]+", x.lower()) if w in AREAS])
        if areas:
            specs["application_area"] = areas[:3]
            added.append("application_area")
    printed = " | ".join(as_list(o.get("claims")) + as_list(o.get("other_specs")))
    present = json.dumps(specs["other"]).lower()
    for rx, attr, value in CLAIMS:
        if re.search(rx, printed, re.I) and not re.search(rx, present, re.I):
            specs["other"].append({"attribute": attr, "value": value})
            added.append("claim")
    spf = re.search(r"\bSPF\s?(\d{1,3})\b", printed, re.I)
    if spf and "spf" not in present:
        specs["other"].append({"attribute": "spf", "value": spf.group(1)})
        added.append("claim")
    age = re.search(r"\b(?:from )?(\d{1,2})\s*\+?\s*(months|years)\b\s*\+?", printed, re.I)
    if age and group.startswith("BABY") and "age" not in present:
        specs["other"].append({"attribute": "age_suitability", "value": f"{age.group(1)}+ {age.group(2).lower()}"})
        added.append("age")
    return added


def enrich(row, src, o):
    """Update one v16 row in place from reading o. Returns {field: added value}."""
    changes = {}
    name, group = src["Product Name"], src["category_group"]
    blocked = set(json.loads(src["do_not_predict_fields"])) if isinstance(src.get("do_not_predict_fields"), str) else set()
    source_text = " ".join(str(src[c]) for c in ("Short Description", "Product Description", "Specifications")
                           if isinstance(src.get(c), str))

    if "ingredient_information" not in blocked and group in CONSUMABLE and json.loads(row["ingredient_information"]) == []:
        items = ingredients(o, name)
        if items:
            changes["ingredient_information"] = items

    if "storage_instructions" not in blocked and json.loads(row["storage_instructions"]) in ([], DEFAULT_STORAGE):
        items = storage(o)
        if items:
            changes["storage_instructions"] = items

    if "variant_attributes" not in blocked:
        va = json.loads(row["variant_attributes"])
        new = {k: v for k, v in variants(o, name, source_text, group, src.get("T_BRAND", "")).items() if not va.get(k)}
        if new:
            changes["variant_attributes"] = {**va, **new}

    if "product_specifications" not in blocked:
        specs = json.loads(row["product_specifications"])
        if add_specs(specs, o, name, group):
            changes["product_specifications"] = specs

    size = net_size(o, name)
    # reference weights are often gross weight, so small gram values are left out
    if ("weight" not in blocked and size and not json.loads(row["weight"] or "{}").get("value")
            and (size[1] == "kg" or (size[1] == "g" and size[0] >= 100))):
        changes["weight"] = {"value": number(size[0]), "unit": size[1]}

    for field, value in changes.items():
        row[field] = json.dumps(value, ensure_ascii=False)
    return changes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", type=int, default=0)
    args = ap.parse_args()
    df = pd.read_csv(BASE, keep_default_na=False)
    test = pd.read_csv("Test_Masked.csv").set_index("record_id")
    readings = {r["id"]: r["out"] for r in map(json.loads, open(READINGS)) if r["out"]}
    counts, log = Counter(), []
    for idx in df.index:
        rid = df.at[idx, "article_id"]
        if rid not in readings:
            continue
        row = df.loc[idx].to_dict()
        before = dict(row)
        changes = enrich(row, test.loc[rid], readings[rid])
        for field in changes:
            df.at[idx, field] = row[field]
            counts[field] += 1
            log.append((rid, test.loc[rid, "Product Name"], field, before[field], row[field]))
    print("rows changed:", len({r[0] for r in log}), dict(counts))
    if args.show:
        random.seed(0)
        for rid, name, field, old, new in random.sample(log, min(args.show, len(log))):
            print(f"{rid} {name} [{field}]\n   was {old[:200]}\n   now {new[:300]}")
    ok, errs = validate_submission_df(df, expected_ids=pd.read_csv("SampleSubmission.csv")["article_id"].tolist(),
                                      test_df=test.reset_index())
    for e in errs[:10]:
        print("  ", e)
    print("Schema validation:", "PASSED" if ok else "FAILED")
    if not ok:
        sys.exit(1)
    df.to_csv(OUT, index=False, lineterminator="\r\n", encoding="utf-8-sig")
    print("Saved", OUT, len(df), "rows")


if __name__ == "__main__":
    main()
