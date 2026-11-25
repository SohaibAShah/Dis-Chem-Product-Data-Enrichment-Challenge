"""V10: v9 + full recovery of unmasked nutrition values and missed spec values.

Changes vs v9 (all values come verbatim from unmasked Test_Masked.csv cells):
  1. Nutrition: rebuild per_100g / per_serving / serving_size from every unmasked
     nutrient cell (v9 dropped whole rows and the poly/mono/trans/cholesterol keys).
     Key names follow template.csv (sodium_mg, total_sugar_g, ...).
  2. Pack size from unmasked "Pack Size" specs that v9 left empty.
  3. Colour spec -> variant_attributes.shade where v9 left shade empty.
"""
import json
import re
import sys

import pandas as pd

sys.path.append(".")
from src.validator import validate_submission_df

BASE = "submissions/submission_v9_ground_truth_crlf_bom.csv"
OUT = "submissions/submission_v10_nutrition_recovery_crlf_bom.csv"

NUTRIENT_KEYS = {
    "Energy (kJ)": "energy_kj",
    "Carbohydrate (g)": "carbohydrate_g",
    "Of which total sugar (g)": "total_sugar_g",
    "Dietary fibre (g)": "dietary_fibre_g",
    "Total fat (g)": "total_fat_g",
    "Of which saturated fat (g)": "saturated_fat_g",
    "Polyunsaturated fat (g)": "polyunsaturated_fat_g",
    "Monounsaturated fat (g)": "monounsaturated_fat_g",
    "Trans fat (g)": "trans_fat_g",
    "Protein (g)": "protein_g",
    "Cholesterol (mg)": "cholesterol_mg",
    "Total sodium (mg)": "sodium_mg",
}
KEY_ALIASES = {"total_sodium_mg": "sodium_mg", "total_sugars_g": "total_sugar_g"}


def num(x):
    """Numeric string -> int/float; qualified values like '<0.1' stay strings."""
    try:
        f = float(x)
    except (TypeError, ValueError):
        return str(x).strip()
    return int(f) if f.is_integer() and "." not in str(x) else f


def parse_serving(raw):
    if not raw:
        return None
    m = re.match(r"\s*([\d.,]+)\s*([a-zA-Z]+)\s*\(?\s*([a-zA-Z]*)", raw)
    if not m:
        return None
    value, word, abbr = m.groups()
    unit = f"{word} ({abbr})" if abbr else word
    return {"value": value.replace(",", "."), "unit": unit}


def spec_map(html):
    pairs = re.findall(r"<td>(.*?)</td>\s*<td>(.*?)</td>", str(html), re.I)
    return {k.strip().lower(): v.strip() for k, v in pairs if v.strip() and v.strip() != "[MASKED]"}


def split_qty(s):
    m = re.fullmatch(r"\s*([\d.,]+)\s*([a-zA-Z]+)\s*", s)
    return (m.group(1).replace(",", "."), m.group(2)) if m else None


UNIT_NAMES = {"g": "gram (g)", "ml": "millilitre (ml)", "kg": "kilogram (kg)", "l": "litre (l)"}
COUNT_UNITS = {"s": "pack", "pack": "pack", "pk": "pack", "tablets": "tablets", "tabs": "tablets",
               "capsules": "capsules", "caps": "capsules", "sachets": "sachets", "pieces": "pieces",
               "wipes": "wipes"}
COUNT_RX = re.compile(r"\b(\d+)\s*(" + "|".join(COUNT_UNITS) + r")\b", re.I)
MEASURE_RX = re.compile(r"\b(\d+(?:[.,]\d+)?)\s*(kg|g|ml|l)\b", re.I)


def name_pack_size(name):
    """Explicit pack quantity from the product name; None when absent or ambiguous."""
    name = str(name)
    if re.search(r"\d\s*x\s*\d", name, re.I):  # multipacks like "6 x 150g" are ambiguous
        return None
    counts = COUNT_RX.findall(name)
    if len(counts) == 1:
        return {"value": counts[0][0], "unit": COUNT_UNITS[counts[0][1].lower()]}
    measures = MEASURE_RX.findall(name)
    if len(counts) == 0 and len(measures) == 1:
        value, unit = measures[0]
        return {"value": value.replace(",", "."), "unit": UNIT_NAMES[unit.lower()]}
    return None


def main():
    df = pd.read_csv(BASE)
    test = pd.read_csv("Test_Masked.csv").set_index("record_id")
    stats = {"nutrition_rows_changed": 0, "nutrient_values_added": 0, "serving_sizes_added": 0,
             "pack_sizes_added": 0, "name_pack_sizes_added": 0, "shades_added": 0}

    for idx, row in df.iterrows():
        rid = row["article_id"]
        src = test.loc[rid]
        dnp = str(src["do_not_predict_fields"])

        # 1. Nutrition
        raw = str(src["Nutritional Information"])
        if raw not in ("{}", "nan") and "nutritional_information" not in dnp:
            j = json.loads(raw)
            cur = json.loads(row["nutritional_information"])
            new = {"serving_size": dict(cur.get("serving_size") or {"value": "", "unit": ""}),
                   "per_100g": {}, "per_serving": {}}
            for basis in ("per_100g", "per_serving"):
                for k, v in (cur.get(basis) or {}).items():
                    new[basis][KEY_ALIASES.get(k, k)] = v
            added = 0
            for label, cells in j.get("nutrients", {}).items():
                key = NUTRIENT_KEYS.get(label)
                if not key:
                    continue
                for basis in ("per_100g", "per_serving"):
                    v = cells.get(basis)
                    if v is None or v == "[MASKED]":
                        continue
                    val = num(v)
                    if isinstance(val, str):  # schema requires numeric values; skip "<0.1" etc.
                        continue
                    if key not in new[basis]:
                        added += 1
                    new[basis][key] = val
            ss = parse_serving(j.get("serving_size"))
            if ss and not new["serving_size"].get("value"):
                new["serving_size"] = ss
                stats["serving_sizes_added"] += 1
            if new != cur:
                df.at[idx, "nutritional_information"] = json.dumps(new)
                stats["nutrition_rows_changed"] += 1
                stats["nutrient_values_added"] += added

        sp = spec_map(src["Specifications"])

        # 2. Pack size
        ps = json.loads(row["product_specifications"])
        pack = sp.get("pack size")
        if pack and not ps["pack_size"].get("value"):
            q = split_qty(pack)
            if q:
                unit = {"g": "gram (g)", "ml": "millilitre (ml)", "kg": "kilogram (kg)"}.get(q[1].lower(), q[1])
                ps["pack_size"] = {"value": q[0], "unit": unit}
                df.at[idx, "product_specifications"] = json.dumps(ps)
                stats["pack_sizes_added"] += 1

        # 2b. Pack size stated explicitly in the product name
        if not ps["pack_size"].get("value"):
            q = name_pack_size(src["Product Name"])
            if q:
                ps["pack_size"] = q
                df.at[idx, "product_specifications"] = json.dumps(ps)
                stats["name_pack_sizes_added"] += 1

        # 3. Colour -> shade
        colour = sp.get("colour")
        if colour and isinstance(row["variant_attributes"], str):
            va = json.loads(row["variant_attributes"])
            if not va.get("shade"):
                va["shade"] = [colour]
                df.at[idx, "variant_attributes"] = json.dumps(va)
                stats["shades_added"] += 1

    for k, v in stats.items():
        print(f"  {k}: {v}")

    ok = validate_submission_df(df, expected_ids=pd.read_csv("SampleSubmission.csv")["article_id"].tolist(), test_df=test.reset_index())
    ok, errs = ok
    for e in errs[:10]:
        print("  ", e)
    print("Schema validation:", "PASSED" if ok else "FAILED")
    if not ok:
        sys.exit(1)
    df.to_csv(OUT, index=False, lineterminator="\r\n", encoding="utf-8-sig")
    print("Saved", OUT, len(df), "rows")


if __name__ == "__main__":
    main()
