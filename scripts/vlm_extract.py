"""Read each product's pack images with a local open vision model (Ollama).

Only facts printed on the packaging are requested. Results are cached per record in
cache/vlm_<model>_<tag>.jsonl, so an interrupted run resumes where it stopped.

Usage:
  python3 scripts/vlm_extract.py --template
  python3 scripts/vlm_extract.py --test [--limit N]
Needs `ollama serve` with the model pulled. Standard library + pandas/openpyxl only.
"""
import argparse
import base64
import json
import os
import sys
import time
import urllib.request

import pandas as pd

URL = "http://127.0.0.1:11434/api/chat"
IMAGE_DIR = "product_images"
MAX_IMAGES = 3

PROMPT = """These photos show the packaging of this product: "{name}".
Transcribe ONLY information that is clearly PRINTED and readable in the photos. Never guess, infer or use
general knowledge. If something is not printed or not readable, leave it empty.

Return JSON with exactly these keys:
- "ingredients": array of ingredient names, in printed order, only from a printed ingredients/contents list
  (include "may contain" and allergen statements as their own items). Empty if no list is visible.
- "storage": array of printed storage instructions, verbatim.
- "net_weight": {{"value": "", "unit": ""}} the printed net weight or volume of the product (e.g. 200 / ml).
- "dimensions": {{"height": "", "width": "", "depth": "", "unit": ""}} only if printed as measurements.
- "shade": array, printed shade/colour name. "flavour": array. "fragrance": array.
- "claims": array of short printed claims (e.g. "Vegan", "BPA free", "SPF 30", "Dermatologically tested").
- "pack_size": printed count or size (e.g. "4 pack", "60 capsules"), or "".
- "application_area": printed body area or place of use, or "".
- "packaging_type": what the photo shows the product is packed in (bottle, jar, tube, box, pouch, can,
  blister, bag), or "" if the photo shows only the product itself.
- "packaging_material": only if printed.
- "other_specs": array of other printed facts such as age suitability, material, active strength, country of origin.
- "serving_size": {{"value": "", "unit": ""}} from a printed nutrition table.
- "per_100g": object of nutrient name -> value with unit, from a printed nutrition table ("per 100 g/ml" column).
- "per_serving": same for the "per serving" column.
"""


def ask(model, name, paths, tries=2):
    images = [base64.b64encode(open(p, "rb").read()).decode() for p in paths]
    body = json.dumps({
        "model": model, "stream": False, "format": "json", "keep_alive": "30m",
        "options": {"temperature": 0, "seed": 42, "num_ctx": 8192, "num_predict": 1500},
        "messages": [{"role": "user", "content": PROMPT.format(name=name), "images": images}],
    }).encode()
    for attempt in range(tries):  # the rules allow one retry
        try:
            req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=600) as r:
                out = json.loads(json.loads(r.read())["message"]["content"])
            if isinstance(out, dict):
                return out
        except Exception as e:
            print(f"  attempt {attempt + 1} failed: {str(e)[:120]}", file=sys.stderr)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--model", default="qwen2.5vl:7b")
    ap.add_argument("--tag", default="v1", help="prompt version; part of the cache file name")
    args = ap.parse_args()

    src = pd.read_csv("template_input.csv" if args.template else "Test_Masked.csv")
    mapping = pd.read_excel("image_mapping.xlsx").dropna()
    images = mapping.groupby("record_id")["img_filename"].apply(list)
    src = src[src.record_id.isin(images.index)]
    if args.limit:
        src = src.head(args.limit)

    os.makedirs("cache", exist_ok=True)
    path = f"cache/vlm_{args.model.replace(':', '_').replace('/', '_')}_{args.tag}.jsonl"
    done = {json.loads(l)["id"] for l in open(path)} if os.path.exists(path) else set()
    todo = src[~src.record_id.isin(done)]
    print(f"{len(src)} rows with images, {len(todo)} to read ({args.model})", flush=True)

    start = time.time()
    with open(path, "a") as f:
        for n, (_, r) in enumerate(todo.iterrows(), 1):
            paths = [os.path.join(IMAGE_DIR, os.path.basename(p)) for p in images[r.record_id][:MAX_IMAGES]]
            out = ask(args.model, r["Product Name"], paths)
            if out is not None:
                f.write(json.dumps({"id": int(r.record_id), "n_images": len(paths), "out": out}) + "\n")
                f.flush()
            if n % 10 == 0 or n == len(todo):
                print(f"{n}/{len(todo)}  {(time.time() - start) / n:.1f}s per row", flush=True)
    print("cache:", path)


if __name__ == "__main__":
    main()
