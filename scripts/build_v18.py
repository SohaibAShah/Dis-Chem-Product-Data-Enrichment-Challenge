"""V18: v17 with open-model descriptions on rows that have no input text.

Only rows where the pack photos gave printed facts are changed, and only sentences that use one of
those facts are kept after the opening sentence; elsewhere v17's text stays.

The text comes from notebooks/dischem_vlm_text.ipynb (Qwen2.5-VL-7B, open weights). It replaces the
earlier Gemini/name-based short and long descriptions. Rows copied from a same-product size twin in
the catalogue (real catalogue text, see build_v16.py) are left alone. A generated text is used only
if it passes the checks below; otherwise v17's text stays.

Usage: python3 scripts/build_v18.py [--show 20]
"""
import argparse
import json
import random
import re
import sys
from collections import Counter

import pandas as pd

sys.path.append(".")
sys.path.append("scripts")
from src.validator import validate_submission_df
from text_v16 import _size_free, size_twin_index

BASE = "submissions/submission_v17_image_facts_crlf_bom.csv"
OUT = "submissions/submission_v18_open_model_text_crlf_bom.csv"
TEXT = "cache/vlm_text_test_v1.jsonl"
FACTS = "cache/vlm_test_qwen7b_v2.jsonl"


def numbers(text):
    return {n.replace(",", ".") for n in re.findall(r"\d+(?:[.,]\d+)?", str(text))}


def drop_unsupported(text, allowed):
    """Remove sentences that state a number found nowhere in the record or on the pack."""
    sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", re.sub(r"\s+", " ", text).strip())
    return " ".join(s for s in sentences if numbers(s) <= allowed)


# size / count / age tokens the model tends to drop from the end of a product name
SIZE_TAIL = re.compile(r"[\s,\-]+(?:\d+(?:[.,\-]\d+)?\s*(?:ml|g|kg|l|mg|cm|mm|m|pack|pieces?|piece|pc|'?s|months?\+?)?\+?)$", re.I)
FACT_KEYS = ("claims", "ingredients", "other_specs", "flavour", "fragrance", "shade", "application_area", "pack_size")
# words too general to show that a sentence rests on something printed on the pack
GENERIC = set("""the and for with from that this your you its are can all any our more than into over each also made make
makes product designed design use used uses using suitable ideal perfect easy daily everyday care skin hair body face
baby babies child children kids adults women men provide provides providing help helps helping support supports offer
offers offering feature features featuring contain contains include includes including formula formulated gentle
healthy health natural quality new great free well look feel day time safe""".split())


def words(text):
    return {w for w in re.findall(r"[a-zà-ÿ]{3,}", str(text).lower())} - GENERIC


def pack_words(fact, name):
    """Distinctive words printed on the pack that the product name does not already give."""
    vals = []
    for k in FACT_KEYS:
        v = (fact or {}).get(k)
        vals += v if isinstance(v, list) else [v] if v else []
    return words(" ".join(map(str, vals))) - words(name)


def lead_with(ld, name):
    """ld opening with the full name, also when the model left the size off; None if it opens otherwise."""
    short = name
    while True:
        if ld.lower().startswith(short.lower()):
            rest = ld[len(short):]
            if short != name:  # drop a size the model wrote in another form ("30's" for "30 Pack")
                rest = re.sub(r"^\s*\d+(?:[.,]\d+)?\s*(?:ml|g|kg|l|mg|'s|pack|pieces?)(?![\w])", "", rest, flags=re.I)
            return name + rest
        cut = SIZE_TAIL.sub("", short)
        if cut == short:
            return None
        short = cut


def grounded(text, pack):
    """The opening sentence plus the later sentences that use a pack word."""
    s = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", text)
    return " ".join(s[:1] + [x for x in s[1:] if words(x) & pack])


def checked(out, name, allowed, pack):
    """(short or None, long) if usable, else None plus the reason."""
    if not isinstance(out, dict):
        return None, "unparsed"
    sd, ld = out.get("short_description"), out.get("long_description")
    if not isinstance(sd, str) or not isinstance(ld, str):
        return None, "missing key"
    sd, ld = drop_unsupported(sd, allowed), drop_unsupported(ld, allowed)
    if re.search(r"[　-鿿Ѐ-ӿ]", sd + ld):
        return None, "foreign script"
    if not 25 <= len(sd) <= 450:
        return None, "short length"
    ld = lead_with(ld, name)
    if ld is None:
        return None, "does not start with name"
    ld = grounded(ld, pack)
    if len(words(ld) & pack) < 2:
        return None, "too few pack facts"
    if not len(name) + 20 <= len(ld) <= 1100:
        return None, "long length"
    if len(words(sd) - words(name)) < 3:  # a short description that only repeats the name
        sd = None
    return (sd, ld), ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", type=int, default=0)
    args = ap.parse_args()
    df = pd.read_csv(BASE, keep_default_na=False)
    test = pd.read_csv("Test_Masked.csv").set_index("record_id")
    twins = size_twin_index(pd.read_csv("unlabelled_data.csv"))
    texts = {r["id"]: r["out"] for r in map(json.loads, open(TEXT))}
    facts = {r["id"]: r["out"] for r in map(json.loads, open(FACTS))}
    why, log = Counter(), []
    for idx in df.index:
        rid = df.at[idx, "article_id"]
        if rid not in texts:
            continue
        src = test.loc[rid]
        if isinstance(src["Short Description"], str) or isinstance(src["Product Description"], str):
            continue
        pack = pack_words(facts.get(rid), f"{src['Product Name']} {df.at[idx, 'online_name']}")
        if not pack:
            why["kept: no pack facts"] += 1
            continue
        twin = twins.get(_size_free(src["Product Name"]))
        if twin is not None and twin["record_id"] != rid:
            why["kept: size twin"] += 1
            continue
        allowed = numbers(f"{src['Product Name']} {df.at[idx, 'online_name']} {src['Specifications']} "
                          f"{json.dumps(facts.get(rid), ensure_ascii=False)}")
        # the long description must open with the submitted name, or with the input name
        new, reason = None, ""
        for name in (df.at[idx, "online_name"], src["Product Name"]):
            new, reason = checked(texts[rid], name, allowed, pack)
            if new:
                break
        if not new:
            why["kept: " + reason] += 1
            continue
        why["replaced"] += 1
        if new[0] is None:
            why["of which short kept"] += 1
            new = (df.at[idx, "short_description"], new[1])
        log.append((rid, src["Product Name"], df.at[idx, "short_description"], new[0],
                    df.at[idx, "long_description"], new[1]))
        df.at[idx, "short_description"], df.at[idx, "long_description"] = new
    print(dict(why))
    if log:
        print("median length, old -> new: short %d -> %d | long %d -> %d" % tuple(
            pd.Series([len(r[i]) for r in log]).median() for i in (2, 3, 4, 5)))
    if args.show:
        random.seed(0)
        for rid, name, osd, nsd, old, new in random.sample(log, min(args.show, len(log))):
            print(f"== {rid} {name}\n  SD old: {osd}\n  SD new: {nsd}\n  LD old: {old}\n  LD new: {new}")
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
