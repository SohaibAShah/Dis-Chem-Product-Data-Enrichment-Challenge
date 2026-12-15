"""V23 "clean": built from scratch, with every value traceable to the product's own record or pack photos.

Sources: that record's cells in Test_Masked.csv, the Qwen2.5-VL-7B pack-photo readings
(notebooks/dischem_vlm_fast.ipynb) and, for records with no input text, Qwen2.5-VL-7B text
(notebooks/dischem_vlm_text.ipynb). Optional --extract adds facts a text model copied from the
record's own text (merge_extract.py). It does not read unlabelled_data.csv or any earlier submission,
adds no default values, and has no per-record hand-written values.

Usage: python3 scripts/build_clean.py [--input I.csv --facts F.jsonl --text T.jsonl --extract E.jsonl --out O.csv]
"""
import argparse
import collections
import difflib
import json
import re
import sys

import pandas as pd

sys.path.append(".")
sys.path.append("scripts")
from build_v10 import NUTRIENT_KEYS, name_pack_size, num, parse_serving, spec_map, split_qty
from build_v17 import enrich, split_commas, unique
from build_v18 import drop_unsupported, grounded, lead_with, numbers, pack_words
from description_claims import claims, evidence_text
from merge_extract import merge
from src.validator import REQUIRED_COLUMNS, validate_submission_df
from storage_recovery import source_sentences
from text_v16 import long_description, online_name, short_description

OUT = "submissions/submission_v23_clean_record_only_crlf_bom.csv"
PACK_UNITS = {"g": "gram (g)", "ml": "millilitre (ml)", "kg": "kilogram (kg)", "l": "litre (l)"}
DIMS = ("height", "width", "depth")
# spec rows that have their own field
OWN_FIELD = {"packaging type", "pack size", "depth", "width", "height", "weight", "certifications", "flavour",
             "serving size", "recyclable packaging", "colour", "color", "application area", "packaging material",
             "fragrance", "shade", "product name", "nutrients", "net weight", "net mass", "volume"}
FLAVOURED = r"food|supplement|nutrition|vitamin|\btea\b|mineral|shake|cereal|baby feeding|infant"
SCENTED = r"bath|fragrance|deodorant|shower|soap"
FLAVOUR_RX = r"\b(vanilla|chocolate|strawberry|banana|orange|cherry|berry|mango|apple|peach|citrus|mint|caramel|blueberry|chamomile)\b"
FRAGRANCE_RX = r"\b(lavender|rose|jasmine|chamomile|eucalyptus|citrus)\b"


def text(x):
    return x.strip() if isinstance(x, str) else ""


def items(value):
    return [v.strip() for v in re.split(r"[,;]", value) if v.strip()]


def listed_ingredients(description):
    """The list that follows an "Ingredients" heading in the record's own description."""
    m = re.search(r"\bIngredients\b\s*([:,]?)\s+(.+?)(?=Key Features:|Usage Instructions:|Storage:|Warnings?:|"
                  r"Specifications|\n\s*\n|$)", description, re.S)
    if not m:
        return []
    block = re.sub(r"\s+", " ", m.group(2)).strip(" .•")
    found = [x for x in split_commas(block.replace("•", ",")) if len(x) <= 120]
    # without a colon the word may be ordinary prose, so require a long comma list
    return unique(found) if len(found) >= (2 if m.group(1) == ":" else 5) else []


def structured(src, spec):
    """Structured fields taken from the record itself."""
    name = src["Product Name"]
    description = f"{text(src['Short Description'])}\n{text(src['Product Description'])}"
    variants = {"shade": [], "flavour": [], "fragrance": [], "other": []}
    for key, labels in (("flavour", ("flavour",)), ("shade", ("colour", "color", "shade")), ("fragrance", ("fragrance",))):
        value = next((spec[k] for k in labels if k in spec), "")
        if value and value.lower() not in ("no", "free", "yes"):
            variants[key] = [value]
    where = f"{src['T_CATEGORY']} {src['T_DEPARTMENT']}".lower()
    for key, group, rx in (("flavour", FLAVOURED, FLAVOUR_RX), ("fragrance", SCENTED, FRAGRANCE_RX)):
        m = re.search(rx, name, re.I)
        if m and not variants[key] and re.search(group, where):
            variants[key] = [m.group(1).title()]

    pack = {"value": "", "unit": ""}
    q = split_qty(spec.get("pack size", ""))
    if q:
        pack = {"value": q[0], "unit": PACK_UNITS.get(q[1].lower(), q[1])}
    else:
        pack = name_pack_size(name) or pack
    other = []
    if spec.get("recyclable packaging", "").lower() == "yes":
        other.append({"attribute": "recyclable_packaging", "value": "Yes"})
    other += [{"attribute": "certification", "value": c} for c in items(spec.get("certifications", ""))]
    other += [{"attribute": re.sub(r"[^a-z0-9]+", "_", k).strip("_"), "value": v}
              for k, v in spec.items() if k not in OWN_FIELD]
    have = {(o["attribute"], o["value"].lower()) for o in other}
    other += [c for c in claims(evidence_text(src["Short Description"], src["Product Description"], src["Specifications"]))
              if (c["attribute"], c["value"].lower()) not in have]
    specs = {"pack_size": pack, "application_area": items(spec.get("application area", "")),
             "packaging_type": spec.get("packaging type", ""),
             "packaging_material": items(spec.get("packaging material", "")), "other": other}

    weight = {"value": "", "unit": ""}
    m = re.match(r"([\d.]+)\s*([a-zA-Z]*)", spec.get("weight", ""))
    multi = re.search(r"\b(\d+)\s*x\s*(\d+(?:[.,]\d+)?)\s*(g|kg)\b", name, re.I)
    single = re.search(r"\b(\d+(?:[.,]\d+)?)\s*(g|kg)\b", name, re.I)
    if m:
        weight = {"value": m.group(1), "unit": m.group(2)}
    elif multi:
        total = int(multi.group(1)) * float(multi.group(2).replace(",", "."))
        weight = {"value": f"{total:g}", "unit": multi.group(3).lower()}
    elif single:
        weight = {"value": single.group(1).replace(",", "."), "unit": single.group(2).lower()}

    dims = {d: spec.get(d, "") for d in DIMS}
    dims = {d: "" if re.search(r"\b(ml|l|pack|piece)", v, re.I) else v for d, v in dims.items()}

    nutrition = {"serving_size": {"value": "", "unit": ""}, "per_100g": {}, "per_serving": {}}
    raw = text(src["Nutritional Information"])
    table = json.loads(raw) if raw not in ("", "{}") else {}
    for label, cells in table.get("nutrients", {}).items():
        for basis in ("per_100g", "per_serving"):
            v = cells.get(basis)
            if label in NUTRIENT_KEYS and v not in (None, "[MASKED]") and not isinstance(num(v), str):
                nutrition[basis][NUTRIENT_KEYS[label]] = num(v)
    serving = parse_serving(table.get("serving_size")) or parse_serving(spec.get("serving size"))
    nutrition["serving_size"] = serving or nutrition["serving_size"]

    return {"ingredient_information": listed_ingredients(description),
            "storage_instructions": source_sentences(description),
            "variant_attributes": variants, "product_specifications": specs, "weight": weight,
            "dimensions": {**dims, "unit": ""}, "nutritional_information": nutrition}


def texts(src, name, generated, fact):
    """(short, long) from the record's text; open-model text only when the record has none."""
    sd, pd_ = text(src["Short Description"]), text(src["Product Description"])
    if sd or pd_:
        short = short_description(sd, pd_ or None) if sd else short_description(re.split(r"(?<=[.!?])\s", pd_)[0])
        return short, long_description(name, pd_ or sd)
    generated = generated if isinstance(generated, dict) else {}
    allowed = numbers(f"{src['Product Name']} {name} {src['Specifications']} {json.dumps(fact, ensure_ascii=False)}")
    pack = pack_words(fact, f"{src['Product Name']} {name}")
    short = drop_unsupported(str(generated.get("short_description", "")), allowed)
    body = drop_unsupported(str(generated.get("long_description", "")), allowed)
    long = lead_with(body, name) or lead_with(body, src["Product Name"])
    # keep the opening sentence plus the sentences that use something printed on the pack
    if long:
        long = grounded(long, pack)
    else:  # the model wrote the name differently or opened another way
        body = grounded(body, pack)
        head = " ".join(body.split()[:len(name.split())])
        if difflib.SequenceMatcher(None, head.lower(), name.lower()).ratio() >= 0.85:  # same name, small slip
            long = name + body[len(head):]
        else:
            long = f"{name}. {body}".strip()
    if re.search(r"[　-鿿Ѐ-ӿ]", short + long):
        short, long = "", f"{name}."
    return short or f"{name}.", long


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="Test_Masked.csv")
    ap.add_argument("--facts", default="cache/vlm_test_qwen7b_v2.jsonl")
    ap.add_argument("--text", default="cache/vlm_text_test_v1.jsonl")
    ap.add_argument("--extract", help="text_extract_*.jsonl from notebooks/dischem_text_extract.ipynb")
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    source = pd.read_csv(args.input)
    facts = {r["id"]: r["out"] for r in map(json.loads, open(args.facts)) if r["out"]}
    generated = {r["id"]: r["out"] for r in map(json.loads, open(args.text))}
    extracted = {r["id"]: r["out"] for r in map(json.loads, open(args.extract))} if args.extract else {}
    count = collections.Counter()
    rows = []
    for _, src in source.iterrows():
        rid = int(src["record_id"])
        name = online_name(src["Product Name"], None, src["T_BRAND"])
        values = structured(src, spec_map(src["Specifications"]))
        short, long = texts(src, name, generated.get(rid), facts.get(rid))
        row = {"article_id": rid, "online_name": name, "short_description": short, "long_description": long,
               **{k: json.dumps(v, ensure_ascii=False) for k, v in values.items()}}
        count.update(merge(row, src, extracted.get(rid)))  # facts the model found in the record's own text
        if rid in facts:
            enrich(row, src, facts[rid])  # pack-photo facts, only where the record gave nothing
        blocked = json.loads(src["do_not_predict_fields"]) if text(src["do_not_predict_fields"]) else []
        for field in blocked:
            if field in values:
                empty = [] if isinstance(values[field], list) else None
                if empty is None:
                    empty = {k: [] if isinstance(v, list) else {} if k.startswith("per_") else
                             {"value": "", "unit": ""} if isinstance(v, dict) else "" for k, v in values[field].items()}
                row[field] = json.dumps(empty)
            elif field in row:
                row[field] = ""
        rows.append(row)
    if extracted:
        print("filled from the text extraction:", dict(count))
    df = pd.DataFrame(rows)[REQUIRED_COLUMNS]
    ids = (pd.read_csv("SampleSubmission.csv")["article_id"].tolist() if args.input == "Test_Masked.csv"
           else source["record_id"].tolist())
    df = df.set_index("article_id").loc[ids].reset_index()[REQUIRED_COLUMNS]
    ok, errs = validate_submission_df(df, expected_ids=ids, test_df=source)
    for e in errs[:10]:
        print("  ", e)
    print("Schema validation:", "PASSED" if ok else "FAILED")
    if not ok:
        sys.exit(1)
    df.to_csv(args.out, index=False, lineterminator="\r\n", encoding="utf-8-sig")
    print("Saved", args.out, len(df), "rows")


if __name__ == "__main__":
    main()
