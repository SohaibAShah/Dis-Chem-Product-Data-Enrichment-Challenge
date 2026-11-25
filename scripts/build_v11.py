"""V11: v10 + key ingredients named in each description + variants stated in product names."""
import json
import sys

import pandas as pd

sys.path.append(".")
sys.path.append("scripts")
from description_ingredients import DESCRIPTION_INGREDIENTS
from name_variants import NAME_VARIANTS
from src.validator import validate_submission_df

BASE = "submissions/submission_v10_nutrition_recovery_crlf_bom.csv"
OUT = "submissions/submission_v11_desc_ingredients_crlf_bom.csv"


def main():
    df = pd.read_csv(BASE)
    test = pd.read_csv("Test_Masked.csv").set_index("record_id")
    added = 0
    for idx, row in df.iterrows():
        rid = row["article_id"]
        items = DESCRIPTION_INGREDIENTS.get(rid)
        if not items or "ingredient_information" in str(test.loc[rid, "do_not_predict_fields"]):
            continue
        cur = row["ingredient_information"]
        if isinstance(cur, str) and cur.strip() not in ("", "[]"):
            continue  # never overwrite an existing value
        df.at[idx, "ingredient_information"] = json.dumps(items)
        added += 1
    print("ingredient rows added:", added, "of", len(DESCRIPTION_INGREDIENTS))

    vadded = 0
    for idx, row in df.iterrows():
        extra = NAME_VARIANTS.get(row["article_id"])
        if not extra:
            continue
        cur = row["variant_attributes"]
        va = json.loads(cur) if isinstance(cur, str) else {"shade": [], "flavour": [], "fragrance": [], "other": []}
        if any(va.values()):
            continue  # never overwrite an existing value
        va.update(extra)
        df.at[idx, "variant_attributes"] = json.dumps(va)
        vadded += 1
    print("variant rows added:", vadded, "of", len(NAME_VARIANTS))
    # Text facts not supported by any input field for that record (sibling contamination).
    TEXT_FIXES = {
        389161: [("La Sante", "Lansinoh")],             # input brand/name is Lansinoh
        182209: [("Plus 360g", "Plus 360's")],          # input says 360's (count), not grams
        482022: [(" 30ml", "")],                        # no size anywhere in the input
        387037001: [(" 200ml", "")],                    # no size anywhere in the input
    }
    fixed = 0
    for idx, row in df.iterrows():
        for old, new in TEXT_FIXES.get(row["article_id"], []):
            for col in ("online_name", "short_description", "long_description"):
                if isinstance(row[col], str) and old in row[col]:
                    df.at[idx, col] = df.at[idx, col].replace(old, new)
                    fixed += 1
    print("unsupported text facts fixed:", fixed)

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
