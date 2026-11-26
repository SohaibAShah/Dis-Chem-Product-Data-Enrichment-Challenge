"""V14: v13 with short/long descriptions rebuilt from each record's own input text
(rows without input text keep their v13 text)."""
import sys

import pandas as pd

sys.path.append(".")
sys.path.append("scripts")
from src.validator import validate_submission_df
from text_from_source import long_description, short_description

BASE = "submissions/submission_v13_storage_claims_crlf_bom.csv"
OUT = "submissions/submission_v14_source_text_crlf_bom.csv"


def main():
    df = pd.read_csv(BASE)
    test = pd.read_csv("Test_Masked.csv").set_index("record_id")
    sd = ld = 0
    for idx, row in df.iterrows():
        src = test.loc[row["article_id"]]
        if isinstance(src["Short Description"], str) and src["Short Description"].strip():
            df.at[idx, "short_description"] = short_description(src["Short Description"])
            sd += 1
        if isinstance(src["Product Description"], str) and src["Product Description"].strip():
            df.at[idx, "long_description"] = long_description(row["online_name"], src["Product Description"])
            ld += 1
    print("short_description rebuilt:", sd, "| long_description rebuilt:", ld)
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
