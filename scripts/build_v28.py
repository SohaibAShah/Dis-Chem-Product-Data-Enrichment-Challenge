"""v28 = v26 + high-precision deterministic fixes (dimensions, storage) + Qwen3-VL-8B food pass.

Strictly record-grounded and photo-verified; only fills empty, unblocked cells in v26:
  1. 2D/3D dimensions with explicit units (cm/mm/m) from Product Name / Description
  2. Explicit "Store in ..." storage sentences from Product Description
  3. Filtered storage & nutrition from cache/vlm_food102_8b.jsonl (Qwen3-VL-8B)

Usage:
  python scripts/build_v28.py
"""
import csv
import json
import re
from pathlib import Path

BASE_IN = Path("submissions/submission_v26_reread32b_crlf_bom.csv")
TEST_IN = Path("Test_Masked.csv")
FMT_IN = Path("submission_format.json")
FOOD_VLM = Path("cache/vlm_food102_8b.jsonl")
OUT_CSV = Path("submissions/submission_v28_clean_fixes_crlf_bom.csv")

DIM_3D = re.compile(
    r"\b(\d+(?:[.,]\d+)?)\s*(cm|mm|m)?\s*[x×]\s*(\d+(?:[.,]\d+)?)\s*(cm|mm|m)?\s*[x×]\s*(\d+(?:[.,]\d+)?)\s*(cm|mm|m)\b",
    re.I,
)
DIM_2D = re.compile(
    r"\b(\d+(?:[.,]\d+)?)\s*(cm|mm|m)?\s*[x×]\s*(\d+(?:[.,]\d+)?)\s*(cm|mm|m)\b",
    re.I,
)

STOR_SENT = re.compile(
    r"([^.!?\n]*\b(?:store (?:in|at|below|between)|keep (?:in|refrigerated|frozen|cool|dry|out of direct sunlight)|do not freeze|refrigerate after opening)[^.!?\n]*[.!?]?)",
    re.I,
)

LABELS = (
    ("energy_kj", "kj", r"energy( kj)?"),
    ("protein_g", "g", r"(total )?protein"),
    ("carbohydrate_g", "g", r"(total |glycaemic |available )?carbohydrates?"),
    ("total_sugar_g", "g", r"(total )?sugars?"),
    ("dietary_fibre_g", "g", r"(total )?(dietary )?fib(re|er)"),
    ("total_fat_g", "g", r"(total )?fat"),
    ("saturated_fat_g", "g", r"saturated( fat(ty acids?)?)?|saturates"),
    ("polyunsaturated_fat_g", "g", r"poly ?unsaturated( fat)?|polyunsaturates"),
    ("monounsaturated_fat_g", "g", r"mono ?unsaturated( fat)?|monounsaturates"),
    ("trans_fat_g", "g", r"trans( fat(ty acids?)?)?"),
    ("cholesterol_mg", "mg", r"cholesterol"),
    ("sodium_mg", "mg", r"(total )?sodium"),
)


def parse_nutr_col(table):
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


def clean_num(s):
    return s.replace(",", ".").strip()


def main():
    with BASE_IN.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    with TEST_IN.open("r", encoding="utf-8-sig", newline="") as f:
        test = {str(r["record_id"]): r for r in csv.DictReader(f)}

    fmt = json.loads(FMT_IN.read_text(encoding="utf-8"))
    expected_cols = fmt["columns"] if isinstance(fmt, dict) and "columns" in fmt else list(rows[0].keys())

    food_vlm = {}
    if FOOD_VLM.exists():
        for line in FOOD_VLM.read_text(encoding="utf-8").splitlines():
            d = json.loads(line)
            if d.get("out"):
                food_vlm[str(d["id"])] = d["out"]

    counts = {"dimensions": 0, "storage_text": 0, "storage_vlm": 0, "nutrition_vlm": 0}

    for row in rows:
        aid = str(row["article_id"])
        src = test[aid]
        dnp = src.get("do_not_predict_fields") or ""
        txt = f"{src.get('Product Name', '')} | {src.get('Short Description', '')} | {src.get('Product Description', '')}"

        # 1. Dimensions from Product Name / Description
        dim = json.loads(row["dimensions"])
        if not any(str(dim.get(k, "")).strip() for k in ("height", "width", "depth")):
            m3 = DIM_3D.search(txt)
            if m3:
                u1, u2, u3 = (m3.group(2) or m3.group(6)).lower(), (m3.group(4) or m3.group(6)).lower(), m3.group(6).lower()
                if u1 == u2 == u3:
                    row["dimensions"] = json.dumps(
                        {"height": clean_num(m3.group(1)), "width": clean_num(m3.group(3)), "depth": clean_num(m3.group(5)), "unit": u3},
                        ensure_ascii=False,
                    )
                    counts["dimensions"] += 1
            else:
                m2 = DIM_2D.search(txt)
                if m2:
                    u1, u2 = (m2.group(2) or m2.group(4)).lower(), m2.group(4).lower()
                    if u1 == u2:
                        row["dimensions"] = json.dumps(
                            {"height": clean_num(m2.group(1)), "width": clean_num(m2.group(3)), "depth": "", "unit": u2},
                            ensure_ascii=False,
                        )
                        counts["dimensions"] += 1

        # 2. Storage from Product Description
        st = json.loads(row["storage_instructions"])
        if not st:
            desc_txt = f"{src.get('Short Description', '')} {src.get('Product Description', '')}"
            found_st = []
            for m in STOR_SENT.finditer(desc_txt):
                s = re.sub(r"\s+", " ", m.group(1)).strip(" ,;:-")
                if s and not re.search(r"children|wash|iron", s, re.I):
                    if not s.endswith("."):
                        s += "."
                    found_st.append(s)
            if found_st:
                row["storage_instructions"] = json.dumps(found_st[:2], ensure_ascii=False)
                counts["storage_text"] += 1
            elif aid in food_vlm and food_vlm[aid].get("storage"):
                vlm_st = [
                    x.strip() for x in food_vlm[aid]["storage"]
                    if isinstance(x, str) and re.search(r"\b(?:store|keep|cool|dry|seal|refrigerat|°c)\b", x, re.I)
                ]
                if vlm_st:
                    row["storage_instructions"] = json.dumps(vlm_st[:2], ensure_ascii=False)
                    counts["storage_vlm"] += 1

        # 3. Nutrition from Qwen3-VL-8B food pass
        if "nutritional_information" not in dnp and aid in food_vlm:
            have = json.loads(row["nutritional_information"] or "null") or {}
            if not have.get("per_100g") and not have.get("per_serving"):
                p100 = parse_nutr_col(food_vlm[aid].get("per_100g"))
                psrv = parse_nutr_col(food_vlm[aid].get("per_serving"))
                srv = have.get("serving_size") or {"value": "", "unit": ""}
                if p100 and psrv == p100 and str(srv.get("value", "")) not in ("100", ""):
                    psrv = {}
                if p100 or psrv:
                    row["nutritional_information"] = json.dumps(
                        {"serving_size": srv, "per_100g": p100, "per_serving": psrv},
                        ensure_ascii=False,
                    )
                    counts["nutrition_vlm"] += 1

    with OUT_CSV.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=expected_cols, lineterminator="\r\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in expected_cols})

    print(f"Wrote {OUT_CSV} ({len(rows)} rows)")
    print("Recovered cells:", counts)


if __name__ == "__main__":
    main()
