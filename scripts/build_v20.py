"""V20: v17 plus weight and dimensions estimated from similar catalogue products.

These are ESTIMATES, not facts stated about the product (approved by the user for this version).
A donor is a product in unlabelled_data.csv with the same category (T_BMC), name size and pack
count, taken from the same brand when one exists. The value is the most common one among the three
donors with the most similar names. Only missing values are filled; nothing in v17 is overwritten.
Weight is the catalogue's weight in grams. Dimensions are unitless, as in the catalogue.

Usage: python3 scripts/build_v20.py [--show 15]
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

BASE = "submissions/submission_v17_image_facts_crlf_bom.csv"
OUT = "submissions/submission_v20_estimated_weight_dims_crlf_bom.csv"
DIMS = ("height", "width", "depth")
MIN_SIDE_MM, MIN_WEIGHT_G = 25, 3
SIZE = r"(\d+(?:[.,]\d+)?)\s?(kg|g|ml|l)\b"


def key(name):
    """(size, g|ml, pack count) for a single-size product; None for sets, multipacks and unsized names."""
    sizes = re.findall(SIZE, name, re.I)
    if len(sizes) != 1 or re.search(r"\d\s?x\s?\d|\+\s", name, re.I):
        return None
    x, unit = float(sizes[0][0].replace(",", ".")), sizes[0][1].lower()
    pack = re.search(r"(\d+)\s?(?:pack|pk)\b", name, re.I)
    return (x * 1000 if unit in ("kg", "l") else x, "ml" if unit in ("ml", "l") else "g",
            pack.group(1) if pack else "1")


def tokens(name):
    return set(re.findall(r"[a-z0-9]+", name.lower()))


def catalogue_values(html):
    """Positive numeric weight/height/width/depth from a Specifications table."""
    out = {}
    for attr, val in re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", html):
        attr, val = attr.strip().lower(), val.strip()
        if attr in ("weight",) + DIMS and re.fullmatch(r"\d+(?:\.\d+)?", val) and float(val) > 0:
            out[attr] = val
    # the catalogue mixes units: a product under 25 "mm" on every side was entered in cm
    sides = [float(out[d]) for d in DIMS if d in out]
    if sides and max(sides) < MIN_SIDE_MM:
        for d in DIMS:
            out.pop(d, None)
    if "weight" in out and float(out["weight"]) < MIN_WEIGHT_G:  # entered in kg
        out.pop("weight")
    return out


def donor_index(catalogue):
    index = collections.defaultdict(list)
    for _, r in catalogue.iterrows():
        k = key(r["Product Name"])
        if not k:
            continue
        donor = (r["record_id"], tokens(r["Product Name"]), catalogue_values(r["Specifications"]))
        if k[1] == "g" and float(donor[2].get("weight", "inf")) < k[0] * int(k[2]):
            donor[2].pop("weight", None)  # gross weight below the net content
        for field in donor[2]:
            if r["T_BRAND"]:
                index[field, r["T_BRAND"], r["T_BMC"], k].append(donor)
            index[field, None, r["T_BMC"], k].append(donor)
    return index


def estimate(index, row, field):
    """(value, tier) for one field of one test row, or None."""
    k = key(row["Product Name"])
    if not k:
        return None
    for tier, brand in (("brand", row["T_BRAND"]), ("category", None)):
        if tier == "brand" and not brand:
            continue
        donors = [d for d in index.get((field, brand, row["T_BMC"], k), []) if d[0] != row["record_id"]]
        if donors:
            name = tokens(row["Product Name"])
            near = sorted(donors, key=lambda d: (-len(name & d[1]) / len(name | d[1]), d[0]))[:3]
            values = [d[2][field] for d in near]
            return max(values, key=values.count), tier  # a tie goes to the most similar name
    return None


def load(cell, keys):
    value = json.loads(cell) if cell.strip() not in ("", "null") else {}
    return {k: str((value or {}).get(k, "")) for k in keys}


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
        blocked = row["do_not_predict_fields"]
        added = {}
        weight = load(df.at[i, "weight"], ("value", "unit"))
        if not weight["value"] and '"weight"' not in blocked:
            got = estimate(index, row, "weight")
            if got:
                df.at[i, "weight"] = json.dumps({"value": got[0], "unit": "g"})
                added["weight"] = got
                count["weight rows", got[1]] += 1
        dims = load(df.at[i, "dimensions"], DIMS + ("unit",))
        known = [float(dims[f]) for f in DIMS if re.fullmatch(r"\d+(?:\.\d+)?", dims[f])]
        in_mm = all(not dims[f] for f in DIMS) or (known and max(known) >= MIN_SIDE_MM)
        if not dims["unit"] and in_mm and '"dimensions"' not in blocked:
            new = {f: g for f in DIMS if not dims[f] and (g := estimate(index, row, f))}
            if new:
                count["dimension rows", "partial" if any(dims[f] for f in DIMS) else "empty"] += 1
                count["dimension values"] += len(new)
                dims.update({f: g[0] for f, g in new.items()})
                df.at[i, "dimensions"] = json.dumps(dims)
                added.update(new)
        if added:
            log.append((rid, row["Product Name"], added))
    for k, v in sorted(count.items(), key=str):
        print(k, v)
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
