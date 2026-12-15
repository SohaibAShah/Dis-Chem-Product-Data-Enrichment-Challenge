"""V22: v17 plus values from the second pack-photo reading (notebooks/dischem_vlm_pass2.ipynb).

Only values v17 leaves empty are filled (the default storage line counts as empty), with v17's
filters. Per product: the longest filtered ingredient list from one photo, the storage lines from
all photos, and the net weight only when the photos that print one agree.

Usage: python3 scripts/build_v22.py [--show 100]
"""
import argparse
import collections
import json
import sys

import pandas as pd

sys.path.append(".")
sys.path.append("scripts")
from build_v17 import OUT as BASE, as_list, enrich, ingredients, net_size
from src.validator import validate_submission_df

READINGS = "cache/vlm_pass2_test.jsonl"
OUT = "submissions/submission_v22_second_photo_pass_crlf_bom.csv"


def merge(outs, name):
    """One reading per product from its per-photo readings."""
    lists = [(len(ingredients(o, name)), o["ingredients"]) for o in outs if o.get("ingredients")]
    weights = {}
    for o in outs:
        size = net_size(o, name)
        if size:
            weights[size] = o["net_weight"]
    return {"ingredients": max(lists, key=lambda x: x[0])[1] if lists else [],
            "storage": [x for o in outs for x in as_list(o.get("storage"))],
            "net_weight": next(iter(weights.values())) if len(weights) == 1 else None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", type=int, default=0)
    args = ap.parse_args()
    df = pd.read_csv(BASE, keep_default_na=False, encoding="utf-8-sig")
    test = pd.read_csv("Test_Masked.csv").set_index("record_id")
    outs = collections.defaultdict(list)
    for r in map(json.loads, open(READINGS)):
        if r.get("out"):
            outs[r["id"]].append(r["out"])
    count, log = collections.Counter(), []
    for idx in df.index:
        rid = df.at[idx, "article_id"]
        if rid not in outs:
            continue
        row = df.loc[idx].to_dict()
        before = dict(row)
        src = test.loc[rid]
        for field in enrich(row, src, merge(outs[rid], src["Product Name"])):
            df.at[idx, field] = row[field]
            count[field] += 1
            log.append((rid, src["Product Name"], field, before[field], row[field]))
    print("rows changed:", len({r[0] for r in log}), dict(count))
    for rid, name, field, old, new in log[:args.show]:
        print(f"{rid} {name} [{field}]\n   was {old[:150]}\n   now {new[:260]}")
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
