"""V19: v17 descriptions plus the pack-fact sentences from v18.

v18 replaced long descriptions with open-model text and scored 0.0011 below v17. Here v17's text is
kept and only sentences from v18 that bring a printed pack word v17 does not mention are appended
(at most two per row). Short descriptions and structured fields are exactly v17's.

Usage: python3 scripts/build_v19.py [--show 20]
"""
import argparse
import json
import random
import re
import sys

import pandas as pd

sys.path.append(".")
sys.path.append("scripts")
from build_v18 import BASE, FACTS, OUT as V18, pack_words, words
from src.validator import validate_submission_df

OUT = "submissions/submission_v19_appended_pack_facts_crlf_bom.csv"
MAX_ADDED, MAX_LEN = 2, 700
GARBLED = ("chamologically",)  # misread pack words seen in review
# closing sales clause, which is the model's opinion and not a pack fact
PADDING = re.compile(r",\s+(?:making|ensuring|which makes|so you|perfect|ideal|providing a (?:healthy|convenient))\b[^.!?]*(?=[.!?]$)", re.I)
VERBS = {"is": "It is", "contains": "It contains", "features": "It features", "offers": "It offers",
         "are": "They are", "contain": "They contain", "feature": "They feature", "offer": "They offer"}


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", text.strip()) if s]


def standalone(sentence, name):
    """The sentence without the repeated product name; None if it cannot be reworded safely."""
    if not sentence.lower().startswith(name.lower()):
        return sentence
    verb, _, rest = sentence[len(name):].strip().partition(" ")
    return f"{VERBS[verb]} {rest}" if verb in VERBS and rest else None


def additions(old, new, name, pack):
    seen, out = words(old), []
    for s in sentences(new):
        s = standalone(s, name)
        if s is None or any(g in s.lower() for g in GARBLED):
            continue
        s = PADDING.sub("", s)
        fresh = (words(s) & pack) - seen
        if fresh:
            out.append((len(fresh), len(out), s))
            seen |= words(s)
    best = sorted(sorted(out, key=lambda x: (-x[0], x[1]))[:MAX_ADDED], key=lambda x: x[1])
    return [s for _, _, s in best]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", type=int, default=0)
    args = ap.parse_args()
    read = lambda p: pd.read_csv(p, keep_default_na=False, encoding="utf-8-sig")
    df, v18 = read(BASE), read(V18)
    assert (df.article_id == v18.article_id).all()
    test = pd.read_csv("Test_Masked.csv")
    names = test.set_index("record_id")["Product Name"]
    facts = {r["id"]: r["out"] for r in map(json.loads, open(FACTS))}
    log = []
    for idx in df.index[df.long_description != v18.long_description]:
        rid, name, old = df.at[idx, "article_id"], df.at[idx, "online_name"], df.at[idx, "long_description"]
        pack = pack_words(facts.get(rid), f"{names[rid]} {name}")
        new = v18.at[idx, "long_description"]
        full = old.rstrip()
        if not full.endswith((".", "!", "?")):
            full += "."
        used = []
        for s in additions(old, new, name, pack):
            if len(full) + len(s) + 1 <= MAX_LEN:
                full += " " + s
                used.append(s)
        if used:
            df.at[idx, "long_description"] = full
            log.append((rid, old, used))
    print("rows extended:", len(log), "| sentences added:", sum(len(u) for *_, u in log),
          "| median chars added:", pd.Series([len(" ".join(u)) for *_, u in log]).median())
    if args.show:
        random.seed(1)
        for rid, old, used in random.sample(log, min(args.show, len(log))):
            print(f"== {rid}\n  v17: {old}\n    + {' '.join(used)}")
    ok, errs = validate_submission_df(df, expected_ids=pd.read_csv("SampleSubmission.csv")["article_id"].tolist(),
                                      test_df=test)
    for e in errs[:10]:
        print("  ", e)
    print("Schema validation:", "PASSED" if ok else "FAILED")
    if not ok:
        sys.exit(1)
    df.to_csv(OUT, index=False, lineterminator="\r\n", encoding="utf-8-sig")
    print("Saved", OUT, len(df), "rows")


if __name__ == "__main__":
    main()
