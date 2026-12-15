"""V21: v20 plus packaging type and recyclable packaging estimated from similar catalogue products.

Like v20's weight and dimensions these are ESTIMATES (approved by the user), filled only where empty.
Donors are catalogue products with a specification table in the same category (T_BMC), from the same
brand when it has at least MIN_DONORS of them. Among the NEAREST donors with the most similar names:
  - packaging type: filled when at least PRESENT of them state one and AGREE of those state the same;
  - recyclable packaging: brand donors only, filled when at least PRESENT of them state "Yes".
Requiring the donors to state the field at all lowers the risk of adding it where none is expected.

Usage: python3 scripts/build_v21.py [--show 20]
"""
import argparse
import collections
import json
import random
import re
import sys

import pandas as pd

sys.path.append(".")
from src.validator import validate_submission_df

BASE = "submissions/submission_v20_estimated_weight_dims_crlf_bom.csv"
OUT = "submissions/submission_v21_estimated_packaging_crlf_bom.csv"
NEAREST, MIN_DONORS, PRESENT, AGREE = 5, 3, 0.6, 0.8


def spec_table(html):
    pairs = re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", html)
    return {a.strip().lower(): b.strip() for a, b in pairs if b.strip() and "MASKED" not in b}


def tokens(name):
    return set(re.findall(r"[a-z]+", name.lower()))


def donor_index(catalogue):
    index = collections.defaultdict(list)
    for _, r in catalogue.iterrows():
        spec = spec_table(r["Specifications"])
        if not spec:
            continue
        donor = (r["record_id"], tokens(r["Product Name"]), spec)
        if r["T_BRAND"]:
            index[r["T_BRAND"], r["T_BMC"]].append(donor)
        index[None, r["T_BMC"]].append(donor)
    return index


def nearest(index, row):
    """(donors, tier): the most similar names, from the brand when it has enough products."""
    for tier, brand in (("brand", row["T_BRAND"]), ("category", None)):
        if tier == "brand" and not brand:
            continue
        donors = [d for d in index.get((brand, row["T_BMC"]), []) if d[0] != row["record_id"]]
        if len(donors) >= MIN_DONORS:
            name = tokens(row["Product Name"])
            donors.sort(key=lambda d: (-len(name & d[1]) / max(len(name | d[1]), 1), d[0]))
            return donors[:NEAREST], tier
    return [], None


def estimate(index, row):
    """{field: (value, tier)} for one product."""
    donors, tier = nearest(index, row)
    out = {}
    if not donors:
        return out
    types = [d[2]["packaging type"] for d in donors if "packaging type" in d[2]]
    if len(types) >= PRESENT * len(donors):
        folded = [t.lower() for t in types]
        top = max(folded, key=folded.count)
        if folded.count(top) >= AGREE * len(types):
            out["packaging_type"] = (types[folded.index(top)], tier)
    yes = sum(d[2].get("recyclable packaging", "").lower() == "yes" for d in donors)
    if tier == "brand" and yes >= PRESENT * len(donors):
        out["recyclable_packaging"] = ("Yes", tier)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", type=int, default=0)
    args = ap.parse_args()
    df = pd.read_csv(BASE, keep_default_na=False, encoding="utf-8-sig")
    test = pd.read_csv("Test_Masked.csv", keep_default_na=False)
    rows = test.set_index("record_id")
    index = donor_index(pd.read_csv("unlabelled_data.csv", keep_default_na=False))
    count, log = collections.Counter(), []
    for i in df.index:
        rid = df.at[i, "article_id"]
        row = dict(rows.loc[rid], record_id=rid)
        cell = df.at[i, "product_specifications"]
        if '"product_specifications"' in row["do_not_predict_fields"]:
            continue
        specs = json.loads(cell) if cell.strip() not in ("", "null") else {}
        specs = specs or {"pack_size": {"value": "", "unit": ""}, "application_area": [],
                          "packaging_type": "", "packaging_material": [], "other": []}
        added = {}
        for field, (value, tier) in estimate(index, row).items():
            if field == "packaging_type" and not specs.get("packaging_type"):
                specs["packaging_type"] = value
            elif field == "recyclable_packaging" and "recyclable" not in cell.lower():
                specs["other"] = list(specs.get("other") or []) + [{"attribute": field, "value": value}]
            else:
                continue
            added[field] = (value, tier)
            count[field, tier] += 1
        if added:
            df.at[i, "product_specifications"] = json.dumps(specs, ensure_ascii=False)
            log.append((rid, row["Product Name"], added))
    for k, v in sorted(count.items()):
        print(k, v)
    print("rows changed", len(log))
    if args.show:
        random.seed(0)
        for rid, name, added in random.sample(log, min(args.show, len(log))):
            print(rid, name, "|", ", ".join(f"{f}={v} ({t})" for f, (v, t) in added.items()))
    ok, errs = validate_submission_df(df, expected_ids=pd.read_csv("SampleSubmission.csv")["article_id"].tolist(),
                                      test_df=pd.read_csv("Test_Masked.csv"))
    for e in errs[:10]:
        print("  ", e)
    print("Schema validation:", "PASSED" if ok else "FAILED")
    if not ok:
        sys.exit(1)
    df.to_csv(OUT, index=False, lineterminator="\r\n", encoding="utf-8-sig")
    print("Saved", OUT, len(df), "rows")


if __name__ == "__main__":
    main()
