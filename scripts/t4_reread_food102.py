"""Run Qwen/Qwen3-VL-8B-Instruct (4-bit) on T4 over /content/dischem_food_102.zip."""
import gc
import json
import os
import re
import subprocess
import sys
import time
import zipfile

T0 = time.time()
subprocess.check_call([sys.executable, "-m", "pip", "-q", "install", "-U", "transformers>=4.57,<6", "accelerate", "bitsandbytes"])

import torch
import transformers
from PIL import Image, ImageOps
from transformers import AutoProcessor, BitsAndBytesConfig, Qwen3VLForConditionalGeneration, set_seed

set_seed(42)
gpu = torch.cuda.get_device_properties(0)
print(f"GPU: {gpu.name} ({gpu.total_memory / 1e9:.1f} GB) | transformers {transformers.__version__}", flush=True)

os.makedirs("/content/food_data", exist_ok=True)
with zipfile.ZipFile("/content/dischem_food_102.zip") as z:
    z.extractall("/content/food_data")

products = json.load(open("/content/food_data/products.json"))
print(f"Loaded {len(products)} products", flush=True)

PROMPT = (
    'These photos show the packaging of this product: "{name}".\n'
    "Transcribe ONLY information clearly PRINTED and readable in the photos. Never guess, infer or use general knowledge.\n\n"
    "Reply with ONE compact JSON object on a single line. Include ONLY the keys for which something is printed; leave all "
    "other keys out. Never repeat an item. Keys:\n"
    '"ingredients": array, ONLY from a list printed under a heading such as "Ingredients", "Contents" or "Composition", '
    'in printed order, including "may contain" / allergen statements. Never from the product name or front artwork.\n'
    '"storage": array of printed instructions on HOW TO STORE the product (temperature, dry place, refrigeration, after opening).\n'
    '"net_weight": {{"value":"","unit":""}} printed net weight or volume.\n'
    '"serving_size": {{"value":"","unit":""}}, "per_100g": {{nutrient: value with unit}}, "per_serving": {{...}} only from a '
    "printed nutrition table."
)

REPO = "Qwen/Qwen3-VL-8B-Instruct"
MAX_IMAGES, MAX_NEW, SIDE = 4, 1200, 32
TARGET, MIN_PIXELS, MAX_PIXELS = 1600 * 32 * 32, 256 * 32 * 32, 1800 * 32 * 32

quant = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_use_double_quant=True,
    bnb_4bit_compute_dtype=torch.float16,
)
model = Qwen3VLForConditionalGeneration.from_pretrained(
    REPO, torch_dtype=torch.float16, device_map={"": 0}, attn_implementation="sdpa", quantization_config=quant
).eval()
processor = AutoProcessor.from_pretrained(REPO)
processor.image_processor.size = {"shortest_edge": MIN_PIXELS, "longest_edge": MAX_PIXELS}
print(f"Model loaded after {(time.time()-T0)/60:.1f} min | VRAM: {torch.cuda.memory_allocated()/1e9:.1f} GB", flush=True)


def load_image(path, scale):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    f = (TARGET * scale / (im.width * im.height)) ** 0.5
    return im.resize([max(SIDE, round(x * f / SIDE) * SIDE) for x in im.size], Image.LANCZOS)


def parse(text):
    m = re.search(r"\{.*\}", text, re.S)
    try:
        out = json.loads(m.group(0)) if m else None
        return out if isinstance(out, dict) else None
    except json.JSONDecodeError:
        return None


OUT = "/content/vlm_food102_8b.jsonl"
with open(OUT, "w") as f:
    pass

for k, p in enumerate(products, 1):
    t = time.time()
    for scale in (1.0, 0.6, 0.35):
        try:
            pics = [load_image(f"/content/food_data/product_images/{fn}", scale) for fn in p["images"][:MAX_IMAGES]]
            content = [{"type": "image"} for _ in pics] + [{"type": "text", "text": PROMPT.format(name=p["name"])}]
            text = processor.apply_chat_template([{"role": "user", "content": content}], tokenize=False, add_generation_prompt=True)
            inputs = processor(text=[text], images=pics, return_tensors="pt").to("cuda")
            with torch.inference_mode():
                gen = model.generate(**inputs, max_new_tokens=MAX_NEW, do_sample=False)
            new = gen[:, inputs.input_ids.shape[1]:]
            ans = processor.batch_decode(new, skip_special_tokens=True)[0]
            break
        except torch.cuda.OutOfMemoryError:
            gc.collect()
            torch.cuda.empty_cache()
            if scale == 0.35:
                ans = ""
                break
    out = parse(ans)
    rec = {"id": p["id"], "scale": scale, "seconds": round(time.time() - t, 1), "out": out}
    if out is None:
        rec["raw"] = ans
    with open(OUT, "a") as f:
        f.write(json.dumps(rec) + "\n")
    if k % 10 == 0 or k <= 3:
        print(f"[{k}/{len(products)}] {p['name'][:40]} -> {ans[:120]}", flush=True)

print(f"Done in {(time.time()-T0)/60:.1f} min", flush=True)
