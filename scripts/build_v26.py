"""v26 = v25 built on the 32B re-read facts, plus nutrition tables read from the pack photos.

Only the reference's nutrient keys with the expected unit are kept, at least three per column, and only where the
record itself has no table. Run scripts/merge_reread_facts.py first, then:
  python3 scripts/build_v26.py --extract cache/text_extract_test_v1.jsonl --facts cache/vlm_test_merged_32b.jsonl
"""
import json
import re
import sys

sys.path.append(".")
sys.path.append("scripts")
import build_v25  # noqa: F401  (applies the v25 patches to build_clean)
import build_v17 as v17
import build_clean as base

LABELS = (("energy_kj", "kj", r"energy( kj)?"), ("protein_g", "g", r"(total )?protein"),
          ("carbohydrate_g", "g", r"(total |glycaemic |available )?carbohydrates?"),
          ("total_sugar_g", "g", r"(total )?sugars?"), ("dietary_fibre_g", "g", r"(total )?(dietary )?fib(re|er)"),
          ("total_fat_g", "g", r"(total )?fat"), ("saturated_fat_g", "g", r"saturated( fat(ty acids?)?)?|saturates"),
          ("polyunsaturated_fat_g", "g", r"poly ?unsaturated( fat)?|polyunsaturates"),
          ("monounsaturated_fat_g", "g", r"mono ?unsaturated( fat)?|monounsaturates"),
          ("trans_fat_g", "g", r"trans( fat(ty acids?)?)?"), ("cholesterol_mg", "mg", r"cholesterol"),
          ("sodium_mg", "mg", r"(total )?sodium"))


def column(table):
    out = {}
    for label, value in (table.items() if isinstance(table, dict) else []):
        low = str(label).lower()
        in_label = re.search(r"\((kj|g|mg)\)", low)
        low = re.sub(r"\([^)]*\)|[#*:†]", " ", low)
        low = " ".join(re.sub(r"\bof which\b|^\s*-", " ", low).split())
        m = re.fullmatch(r"\s*(\d+(?:[.,]\d+)?)\s*(kj|g|mg)?\s*", str(value).lower())
        for key, unit, rx in LABELS:
            if m and re.fullmatch(rx, low) and (m.group(2) or (in_label and in_label.group(1))) == unit:
                x = float(m.group(1).replace(",", "."))
                out.setdefault(key, int(x) if x.is_integer() else x)
    return out if len(out) >= 3 else {}


old_enrich = base.enrich


def enrich(row, src, o):
    changes = old_enrich(row, src, o)
    have = json.loads(row["nutritional_information"] or "null") or {}
    if src["category_group"] in v17.FOOD and not have.get("per_100g") and not have.get("per_serving"):
        per_100g, per_serving = column(o.get("per_100g")), column(o.get("per_serving"))
        if per_100g or per_serving:
            size = have.get("serving_size") or {}
            read = o.get("serving_size")
            if not size.get("value") and isinstance(read, dict) and read.get("value"):
                size = base.parse_serving(f"{read['value']} {read.get('unit', '')}") or size
            row["nutritional_information"] = json.dumps(
                {"serving_size": size or {"value": "", "unit": ""}, "per_100g": per_100g, "per_serving": per_serving},
                ensure_ascii=False)
    return changes


base.enrich = enrich
base.OUT = "submissions/submission_v26_reread32b_crlf_bom.csv"

if __name__ == "__main__":
    base.main()
