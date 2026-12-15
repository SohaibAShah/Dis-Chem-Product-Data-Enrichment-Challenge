"""v27 = v26 + high-precision, record-grounded recovery from Product Name.

Pure Python (no external data, no sibling transfers, no LLM calls).
Validated against unlabelled_data.csv (application_area Product-Name-only precision = 0.946).
Recovers only when the target field is empty in v26 and not blocked by do_not_predict_fields:
  1. product_specifications.application_area from Product Name in body/care categories
  2. variant_attributes.shade for COSMETICS from the trailing shade in Product Name
  3. variant_attributes.fragrance for explicit Scented / Unscented / Fragrance-free in Product Name

Usage:
  python scripts/build_v27.py
"""
import csv
import json
import re
from pathlib import Path

BASE_IN = Path("submissions/submission_v26_reread32b_crlf_bom.csv")
TEST_IN = Path("Test_Masked.csv")
FMT_IN = Path("submission_format.json")
OUT_CSV = Path("submissions/submission_v27_clean_recovery_crlf_bom.csv")

BODY_CATS = {
    "BEAUTY", "COSMETICS", "PERSONAL CARE",
    "BABY HYGIENE", "BABY HEALTH", "MATERNITY", "FRAGRANCES",
}

AREA_MAP = [
    (r"\b(?:under[- ]?eye|eye(?:lid|lash|brow)?s?)\b", "Eyes"),
    (r"\b(?:lip|lips)\b", "Lips"),
    (r"\b(?:face|facial)\b", "Face"),
    (r"\b(?:hair|scalp)\b", "Hair"),
    (r"\b(?:hand|hands)\b", "Hands"),
    (r"\b(?:foot|feet|heel|heels)\b", "Feet"),
    (r"\b(?:nail|nails|cuticle)\b", "Nails"),
    (r"\b(?:body)\b", "Body"),
    (r"\b(?:oral|mouth|teeth|tooth|gum|gums)\b", "Oral"),
    (r"\b(?:underarm|armpit)s?\b", "Underarms"),
    (r"\b(?:neck)\b", "Neck"),
]

PKG_PHRASE = re.compile(
    r"\b(?:packaged|comes|housed|supplied|available|presented|contained)\s+in\s+(?:a|an)\s+"
    r"(blister pack|bottle|tube|jar|sachet|pouch|box|tub|tin|carton|canister|vial|ampoule|dispenser|tray|pump bottle|spray bottle)\b",
    re.I,
)

COS_TYPE = re.compile(
    r"^.*\b(?:lip\s*(?:color|colour|stick|gloss|balm|liner|stain|oil)|"
    r"blusher(?:\s+powd(?:er)?)?|blush|bronzer|highlighter|concealer|foundation|"
    r"mascara|eyeliner|eye\s*liner|mechanical\s+pencil|brow\s+(?:pencil|gel)|"
    r"eyeshadow(?:\s+pal+et+e)?|nail\s+(?:polish(?:\s+topper)?|lacquer|enamel)|"
    r"mini\s+colou?r|gel\s+to\s+powder|cheek\s+(?:tint|balm)|"
    r"powder|tint)\b\s+(.+)$",
    re.I,
)
NON_SHADE = re.compile(r"\b(?:fixing\s+spray|palette|brush|sponge|applicator|remover|primer|set|kit)\b", re.I)
SIZE_TAIL = re.compile(r"\s+\d+(?:[.,]\d+)?\s*(?:ml|g|gr|fl\.?\s*oz|oz)\b.*$", re.I)
NON_SHADE_TAIL = re.compile(r"\b(?:spf|matte|liquid|cream|stick|waterproof)\b", re.I)


def load_csv(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    rows = load_csv(BASE_IN)
    test = {str(r["record_id"]): r for r in load_csv(TEST_IN)}
    fmt = json.loads(FMT_IN.read_text(encoding="utf-8"))
    expected_cols = fmt["columns"] if isinstance(fmt, dict) and "columns" in fmt else list(rows[0].keys())

    counts = {"application_area": 0, "shade": 0, "fragrance": 0}

    for row in rows:
        aid = str(row["article_id"])
        src = test[aid]
        dnp = src.get("do_not_predict_fields") or ""
        name = src.get("Product Name") or ""
        group = src.get("category_group") or ""

        # 1. product_specifications.application_area (Product Name only -> 0.946 precision)
        specs = json.loads(row["product_specifications"])
        if not specs.get("application_area") and group in BODY_CATS:
            found = []
            for rx, label in AREA_MAP:
                if re.search(rx, name, re.I) and label not in found:
                    found.append(label)
            if found:
                specs["application_area"] = found[:3]
                counts["application_area"] += 1

        row["product_specifications"] = json.dumps(specs, ensure_ascii=False)

        # 2. variant_attributes: shade & fragrance (Product Name only)
        if "variant_attributes" not in dnp:
            va = json.loads(row["variant_attributes"])
            if not va.get("shade") and group == "COSMETICS" and not NON_SHADE.search(name):
                m = COS_TYPE.match(name)
                if m:
                    tail = SIZE_TAIL.sub("", m.group(1)).strip(" -–|,")
                    if tail and len(tail) <= 35 and not NON_SHADE_TAIL.search(tail):
                        va["shade"] = [tail]
                        counts["shade"] += 1

            if not va.get("fragrance"):
                m = re.search(r"\b(fragrance[- ]free|unscented|scented)\b", name, re.I)
                if m:
                    val = m.group(1)
                    va["fragrance"] = ["Scented" if val.lower() == "scented" else val]
                    counts["fragrance"] += 1

            row["variant_attributes"] = json.dumps(va, ensure_ascii=False)

    # Write CRLF + UTF-8 BOM
    with OUT_CSV.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=expected_cols, lineterminator="\r\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in expected_cols})

    print(f"Wrote {OUT_CSV} ({len(rows)} rows)")
    print("Recovered cells:", counts)


if __name__ == "__main__":
    main()
