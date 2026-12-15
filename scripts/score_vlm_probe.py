"""Compare the stronger photo readers (notebooks/dischem_vlm_probe.ipynb) with the current 7B readings.

Template products are checked against template.csv. Test products have no answers: the script counts
what survives the build_v17 filters and lists every value for checking against the photos.

Usage: python3 scripts/score_vlm_probe.py [--list]
"""
import argparse
import json
import os
import sys

import pandas as pd

sys.path.append(".")
sys.path.append("scripts")
import build_v17 as v17
from src.evaluator import calculate_f1, evaluate_key_values, evaluate_list_field, parse_cell

RUNS = {"7b": ("cache/vlm_template_qwen7b_v2.jsonl", "cache/vlm_test_qwen7b_v2.jsonl"),
        "8b": ("cache/vlm_probe_qwen3vl_8b.jsonl",) * 2,
        "32b": ("cache/vlm_probe_qwen3vl_32b.jsonl",) * 2}
FIELDS = ("ingredients", "storage", "weight", "dimensions", "nutrition", "variants")


def facts(o, name):
    """The values of one reading, per field, after the same filters the submission uses."""
    o = o or {}
    size = v17.net_size(o, name)
    table = {f"{basis}.{k}": str(v) for basis in ("per_100g", "per_serving")
             for k, v in (o.get(basis) if isinstance(o.get(basis), dict) else {}).items()}
    dims = o.get("dimensions") if isinstance(o.get("dimensions"), dict) else {}
    return {"ingredients": v17.ingredients(o, name), "storage": v17.storage(o),
            "weight": [f"{v17.number(size[0])} {size[1]}"] if size else [],
            "dimensions": [f"{k}={v}" for k, v in dims.items() if v and k != "unit"],
            "nutrition": [f"{k}={v}" for k, v in table.items()],
            "variants": [f"{k}={x}" for k in ("shade", "flavour", "fragrance") for x in v17.as_list(o.get(k))]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    sample = {r["id"]: r["split"] for r in map(json.loads, open(RUNS["8b"][0]))}
    names = {}
    for path in ("template_input.csv", "Test_Masked.csv"):
        names.update(pd.read_csv(path).set_index("record_id")["Product Name"].to_dict())
    got = {}
    for run, paths in RUNS.items():
        if not all(os.path.exists(p) for p in paths):
            continue
        recs = {r["id"]: r["out"] for p in dict.fromkeys(paths) for r in map(json.loads, open(p))}
        got[run] = {i: facts(recs.get(i), names[i]) for i in sample}
    for split in ("template", "test"):
        ids = [i for i, s in sample.items() if s == split]
        print(f"\n{split}: {len(ids)} products | products with a value (total values)")
        for f in FIELDS:
            print(f"  {f:12}" + "".join(f" {run}: {sum(bool(g[i][f]) for i in ids):2} ({sum(len(g[i][f]) for i in ids):3})"
                                        for run, g in got.items()))
    ref = pd.read_csv("template.csv").set_index("article_id")
    ids = [i for i, s in sample.items() if s == "template"]
    print("\ntemplate F1 against the reference (these products only)")
    for field, f in (("ingredient_information", "ingredients"), ("storage_instructions", "storage"),
                     ("weight", "weight"), ("nutritional_information", "nutrition")):
        line = f"  {field:24}"
        for run, g in got.items():
            tp = fp = fn = 0
            for i in ids:
                want, have = parse_cell(ref.at[i, field]), g[i][f]
                if f == "weight":
                    w = dict(zip(("value", "unit"), have[0].split())) if have else {}
                    t, p, n = evaluate_key_values(w, want if isinstance(want, dict) else {})
                elif f == "nutrition":
                    pred = {}
                    for x in have:
                        key, val = x.split("=", 1)
                        basis, nutrient = key.split(".", 1)
                        pred.setdefault(basis, {})[nutrient] = val
                    t = p = n = 0
                    for basis in ("per_100g", "per_serving"):
                        a, b, c = evaluate_key_values(pred.get(basis, {}), (want or {}).get(basis, {}))
                        t, p, n = t + a, p + b, n + c
                else:
                    t, p, n = evaluate_list_field(have, want or [])
                tp, fp, fn = tp + t, fp + p, fn + n
            line += f" {run}: {calculate_f1(tp, fp, fn):.3f}"
        print(line)
    if args.list:
        for i, split in sample.items():
            if split == "test":
                print(f"\n== {i} {names[i]}")
                for f in FIELDS:
                    for run, g in got.items():
                        if g[i][f]:
                            print(f"  {f} [{run}] {g[i][f]}")


if __name__ == "__main__":
    main()
