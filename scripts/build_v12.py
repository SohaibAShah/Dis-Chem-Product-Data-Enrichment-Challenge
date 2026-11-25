"""V12: v11 + packaging facts and application areas stated in each product's own description."""
import json
import sys

import pandas as pd

sys.path.append(".")
sys.path.append("scripts")
from description_application_area import DESCRIPTION_APPLICATION_AREA
from description_packaging import DESCRIPTION_PACKAGING
from src.validator import validate_submission_df

BASE = "submissions/submission_v11_desc_ingredients_crlf_bom.csv"
OUT = "submissions/submission_v12_packaging_crlf_bom.csv"


def main():
    df = pd.read_csv(BASE)
    test = pd.read_csv("Test_Masked.csv").set_index("record_id")
    n = 0
    for idx, row in df.iterrows():
        facts = dict(DESCRIPTION_PACKAGING.get(row["article_id"], {}))
        if row["article_id"] in DESCRIPTION_APPLICATION_AREA:
            facts["application_area"] = DESCRIPTION_APPLICATION_AREA[row["article_id"]]
        if not facts:
            continue
        ps = json.loads(row["product_specifications"])
        changed = False
        if facts.get("packaging_type") and not ps["packaging_type"]:
            ps["packaging_type"] = facts["packaging_type"]; changed = True
        if facts.get("packaging_material") and not ps["packaging_material"]:
            ps["packaging_material"] = facts["packaging_material"]; changed = True
        if facts.get("application_area") and not ps["application_area"]:
            ps["application_area"] = facts["application_area"]; changed = True
        for o in facts.get("other", []):
            if all(x.get("attribute") != o["attribute"] for x in ps["other"]):
                ps["other"].append(o); changed = True
        if changed:
            df.at[idx, "product_specifications"] = json.dumps(ps)
            n += 1
    print("spec rows changed:", n)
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
