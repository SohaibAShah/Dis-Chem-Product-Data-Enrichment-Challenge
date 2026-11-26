"""Condense each record's own description text into the catalogue style with Gemini.

Only the record's input text goes in, and the prompt forbids adding facts, so this rewrites
rather than enriches. Results are cached in cache/llm_condense_<model>.jsonl (keyed by record_id).

Usage:
  python3 scripts/llm_condense.py --template            # the 14 template rows (for scoring)
  python3 scripts/llm_condense.py --test [--limit N]    # test rows that have input text
Needs google-genai on PYTHONPATH and GEMINI_API_KEY (env or ~/.bashrc).
"""
import argparse
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
from google import genai
from google.genai import types

PROMPT = """You rewrite one product's catalogue text for an online pharmacy/retail catalogue.
Use ONLY facts stated in the SOURCE below. Never add facts, numbers, claims or benefits that are not in it.
An accurate omission is better than a plausible invention.

PRODUCT NAME: {name}

SOURCE SHORT DESCRIPTION:
{sd}

SOURCE PRODUCT DESCRIPTION:
{pd}

Write JSON with two keys:
- "long_description": one factual paragraph, third person. It MUST start with the exact
  product name "{name}" followed by "is" / "are" / a verb. Keep EVERY concrete stated fact (what it is,
  features, materials, actives, sizes, ages, test results, certifications, usage instructions), reusing the
  source wording where possible. Only remove: repeated points, subjective sales talk ("delicious", "perfect
  gift", "indulge"), second-person exhortations, footnote markers, ingredient lists, storage instructions
  and warnings. If the short description states a fact the product description lacks, include it.
- "short_description": 1-2 sentences summarising the product. Reuse the source short description's own
  wording where it is factual; drop sales talk and anything cut off mid-sentence.
"""


def api_key():
    key = os.environ.get("GEMINI_API_KEY")
    if not key and os.path.exists(os.path.expanduser("~/.bashrc")):
        for line in open(os.path.expanduser("~/.bashrc")):
            if line.startswith("export GEMINI_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
    return key


def clip(x, n=3500):
    x = re.sub(r"[ \t]+", " ", str(x) if isinstance(x, str) else "").strip()
    return x[:n]


def call(client, model, record, tries=5):
    prompt = PROMPT.format(name=record["name"], sd=clip(record["sd"]) or "(none)", pd=clip(record["pd"]) or "(none)")
    for attempt in range(tries):
        try:
            res = client.models.generate_content(
                model=model, contents=prompt,
                config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.0))
            out = json.loads(res.text)
            if isinstance(out, list):
                out = out[0]
            return {"long_description": str(out.get("long_description", "")).strip(),
                    "short_description": str(out.get("short_description", "")).strip()}
        except Exception as e:  # rate limits, bad JSON
            print(f"  {record['id']} attempt {attempt + 1}: {str(e)[:100]}", file=sys.stderr)
            time.sleep(2 ** attempt + 1)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--model", default="gemini-3.5-flash-lite")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--tag", default="v2", help="prompt version; part of the cache file name")
    args = ap.parse_args()

    if args.template:
        src = pd.read_csv("template_input.csv")
        names = pd.read_csv("template.csv").set_index("article_id")["online_name"]  # name is not what's scored here
    else:
        sys.path[:0] = ["scripts"]
        src = pd.read_csv("Test_Masked.csv")
        names = pd.read_csv("submissions/submission_v16_text_fields_crlf_bom.csv").set_index("article_id")["online_name"]
    src = src[src["Product Description"].notna()]
    if args.limit:
        src = src.head(args.limit)

    os.makedirs("cache", exist_ok=True)
    path = f"cache/llm_condense_{args.model}_{args.tag}.jsonl"
    done = {}
    if os.path.exists(path):
        for line in open(path):
            r = json.loads(line)
            done[r["id"]] = r
    todo = [{"id": int(r["record_id"]), "name": names[r["record_id"]], "sd": r["Short Description"],
             "pd": r["Product Description"]} for _, r in src.iterrows() if int(r["record_id"]) not in done]
    print(f"{len(src)} rows, {len(todo)} to call ({args.model})")

    client = genai.Client(api_key=api_key())
    with open(path, "a") as f, ThreadPoolExecutor(args.workers) as pool:
        for rec, out in zip(todo, pool.map(lambda r: call(client, args.model, r), todo)):
            if out:
                f.write(json.dumps({"id": rec["id"], **out}) + "\n")
                f.flush()
    print("cache:", path)


if __name__ == "__main__":
    main()
