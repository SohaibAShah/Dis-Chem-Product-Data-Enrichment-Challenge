"""Replace the 7B ingredients, storage and nutrition readings with the 32B re-read where it parsed.

Other keys (weight, variants, ...) stay from the 7B. Percentages are dropped from the nutrition tables
(the 32B sometimes puts %RDA columns under per_100g). Usage: python3 scripts/merge_reread_facts.py
"""
import json

KEYS = ("ingredients", "storage", "serving_size", "per_100g", "per_serving")
new = {r["id"]: r["out"] for r in map(json.loads, open("cache/vlm_reread_32b.jsonl")) if r["out"]}
used = dropped = 0
with open("cache/vlm_test_merged_32b.jsonl", "w") as f:
    for rec in map(json.loads, open("cache/vlm_test_qwen7b_v2.jsonl")):
        reread = new.get(rec["id"])
        if reread:
            used += 1
            out = {k: v for k, v in (rec["out"] or {}).items() if k not in KEYS}
            for k in KEYS:
                v = reread.get(k)
                if k.startswith("per_") and isinstance(v, dict):
                    kept = {n: x for n, x in v.items() if "%" not in str(x)}
                    dropped += len(v) - len(kept)
                    v = kept
                if v:
                    out[k] = v
            rec["out"] = out
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
print(f"replaced in {used} products; dropped {dropped} percentage values")
