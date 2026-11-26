"""V16: v15 with the three text fields reworked (see text_v16.py).

- online_name: input Product Name, lightly normalised; v15's rewrite kept only when every word
  is supported by the input (reverts invented flavours, wrong products, duplicated brands).
- short_description: input text with 400-char truncation repaired and "Specifications" spill cut.
- long_description: v14 rules plus usage text after a bare "Specifications", minus bullets that repeat
  the body; any description that opened with the old v15 name now opens with the new name.
- rows with no input text whose product exists in the catalogue in another size (17) take that
  twin's text with the size swapped.
"""
import sys

import pandas as pd

sys.path.append(".")
sys.path.append("scripts")
from src.validator import validate_submission_df
from text_v16 import _size_free, from_size_twin, long_description, online_name, short_description, size_twin_index

BASE = "submissions/submission_v15_default_storage_crlf_bom.csv"
OUT = "submissions/submission_v16_text_fields_crlf_bom.csv"


def main():
    df = pd.read_csv(BASE)
    test = pd.read_csv("Test_Masked.csv").set_index("record_id")
    twins = size_twin_index(pd.read_csv("unlabelled_data.csv"))
    n_name = n_sd = n_ld = n_twin = 0
    for idx, row in df.iterrows():
        src = test.loc[row["article_id"]]
        old_name = row["online_name"]
        name = online_name(src["Product Name"], old_name, src["T_BRAND"])
        if name != old_name:
            df.at[idx, "online_name"] = name
            n_name += 1
        twin = None if isinstance(src["Short Description"], str) else twins.get(_size_free(src["Product Name"]))
        if twin is not None and twin["record_id"] != row["article_id"]:
            sd, ld = from_size_twin(name, src["Product Name"], twin)
            df.at[idx, "short_description"], df.at[idx, "long_description"] = sd, ld
            n_twin += 1
            continue
        if isinstance(src["Short Description"], str) and src["Short Description"].strip():
            new = short_description(src["Short Description"], src["Product Description"])
            n_sd += new != row["short_description"]
            df.at[idx, "short_description"] = new
        if isinstance(src["Product Description"], str) and src["Product Description"].strip():
            new = long_description(name, src["Product Description"])
        else:
            new = str(row["long_description"])
            if name != old_name and new.startswith(old_name):
                new = name + new[len(old_name):]
        n_ld += new != row["long_description"]
        df.at[idx, "long_description"] = new
    print(f"changed vs v15: online_name {n_name} | short_description {n_sd} | long_description {n_ld}"
          f" | text from same-product size twin {n_twin}")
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
