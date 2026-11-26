"""V13: v12 + missing sentences from each record's own "Storage:" section
+ certification-style claims stated in its own text (vegan, cruelty free, BPA free, ...)."""
import json
import sys

import pandas as pd

sys.path.append(".")
sys.path.append("scripts")
from description_claims import claims, evidence_text
from src.validator import validate_submission_df
from storage_recovery import merge

BASE = "submissions/submission_v12_packaging_crlf_bom.csv"
OUT = "submissions/submission_v13_storage_claims_crlf_bom.csv"
STORAGE_SKIP = {388507}  # the extra sentence only re-combines lines already present
TYPO_FIXES = {"dif ferent": "different"}


def main():
    df = pd.read_csv(BASE)
    test = pd.read_csv("Test_Masked.csv").set_index("record_id")
    st_rows = cl_rows = 0
    for idx, row in df.iterrows():
        rid = row["article_id"]
        src = test.loc[rid]
        dnp = str(src["do_not_predict_fields"])
        desc = f"{src['Short Description'] if isinstance(src['Short Description'], str) else ''} \n " \
               f"{src['Product Description'] if isinstance(src['Product Description'], str) else ''}"

        if rid not in STORAGE_SKIP and "storage_instructions" not in dnp:
            cur = row["storage_instructions"]
            cur = json.loads(cur) if isinstance(cur, str) and cur.strip() else []
            new, added = merge(cur, desc)
            if added:
                for bad, good in TYPO_FIXES.items():
                    new = [s.replace(bad, good) for s in new]
                df.at[idx, "storage_instructions"] = json.dumps(new)
                st_rows += 1

        ps = json.loads(row["product_specifications"])
        have = {(o["attribute"], o["value"].lower()) for o in ps["other"]}
        new_claims = [c for c in claims(evidence_text(src["Short Description"], src["Product Description"],
                                                      src["Specifications"]))
                      if (c["attribute"], c["value"].lower()) not in have]
        if new_claims:
            ps["other"].extend(new_claims)
            df.at[idx, "product_specifications"] = json.dumps(ps)
            cl_rows += 1

    print("storage rows extended:", st_rows, "| claim rows extended:", cl_rows)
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
