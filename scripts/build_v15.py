"""V15 (calibrated bet, NOT evidence-based per record): v14 + a default
"Store in a cool, dry place." for products whose storage is empty, limited to consumable
categories where catalogue descriptions most often carry storage text.

Why: 8/14 template ground-truth rows have storage (mostly this phrase), including rows with
no input text at all. Breaks the CLAUDE.md "no plausible invention" guardrail by user decision
(2026-11-26); keep v14 as the evidence-only fallback.
"""
import json
import re
import sys

import pandas as pd

sys.path.append(".")
from src.validator import validate_submission_df

BASE = "submissions/submission_v14_source_text_crlf_bom.csv"
OUT = "submissions/submission_v15_default_storage_crlf_bom.csv"
DEFAULT = "Store in a cool, dry place."

# Catalogue share of descriptions with a "Storage:" section: 57%, 41%, 35%, 34%, 30%, 28%.
CATEGORIES = {"BABY HYGIENE", "VITAMINS / HERBAL", "BABY FOOD AND FEEDING", "NUTRITION CATEGORY",
              "PERSONAL CARE", "MATERNITY"}
# Accessories / hardware inside those categories.
EXCLUDE_DEPARTMENTS = {"BABY FEEDING", "GROOMING SETS AND ACCESSORIES", "MATERNITY ACCESSORIES",
                       "MATERNITY WEAR", "SHAVING", "FOOTCARE", "ORAL CARE"}

# Non-consumables by name (storage text is rare for these).
NON_CONSUMABLE = re.compile(r"\b(headband|brush|comb|pads?|cushion|razor|clipper|trimmer|massager|floss\w*|cloth|sponge|"
                            r"accessor\w*|belt|shaker|scrunchie|ponytailer|clip|mirror|towel|candles?|gown|bra|"
                            r"tweezer|scissors|file|cup|teat|soother|dummy|pump|kit|pony|wash bottle)\b"
                            # chilled/frozen goods and fragrances, where "cool, dry place" is wrong or unusual
                            r"|\b(frozen|chilled|kefir|cold pressed|juice|yoghurt|edt|edp|eau de|pure game)\b", re.I)


def main():
    df = pd.read_csv(BASE)
    test = pd.read_csv("Test_Masked.csv").set_index("record_id")
    n = 0
    for idx, row in df.iterrows():
        src = test.loc[row["article_id"]]
        if src["category_group"] not in CATEGORIES or src["T_DEPARTMENT"] in EXCLUDE_DEPARTMENTS:
            continue
        if NON_CONSUMABLE.search(str(src["Product Name"])):
            continue
        if "storage_instructions" in str(src["do_not_predict_fields"]):
            continue
        cur = row["storage_instructions"]
        if isinstance(cur, str) and cur.strip() not in ("", "[]"):
            continue
        df.at[idx, "storage_instructions"] = json.dumps([DEFAULT])
        n += 1
    print("default storage added:", n)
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
