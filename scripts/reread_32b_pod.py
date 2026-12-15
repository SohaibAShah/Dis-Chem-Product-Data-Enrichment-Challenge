import os
import gc, glob, json, re, time
import torch
import transformers
from PIL import Image, ImageOps
from transformers import AutoProcessor, BitsAndBytesConfig, Qwen3VLForConditionalGeneration, set_seed
T0 = time.time()
set_seed(42)
assert torch.cuda.is_available(), 'No GPU: Settings -> Accelerator -> GPU T4 x2'
assert torch.cuda.device_count() == 1, 'More than one GPU visible: restart the session and run from the top'
gpu = torch.cuda.get_device_properties(0)
print(gpu.name, round(gpu.total_memory/1e9, 1), 'GB | transformers', transformers.__version__)
hits = glob.glob('/workspace/dischem/input/**/products.json', recursive=True)
assert hits, 'Add the private dataset made from dischem_reread_data.zip'
ROOT = os.path.dirname(hits[0])
IMG = {os.path.basename(p): p for p in glob.glob('/workspace/dischem/input/**/*.*', recursive=True)}
products = json.load(open(hits[0]))
missing = [f for p in products for f in p['images'] if f not in IMG]
assert not missing, f'{len(missing)} photos missing, e.g. {missing[:3]}'
print(len(products), 'products')
OUT = '/workspace/dischem/vlm_reread_32b.jsonl'

PROMPT = "These photos show the packaging of this product: \"{name}\".\nTranscribe ONLY information clearly PRINTED and readable in the photos. Never guess, infer or use general knowledge.\n\nReply with ONE compact JSON object on a single line. Include ONLY the keys for which something is printed; leave all\nother keys out. Never repeat an item. Keys:\n\"ingredients\": array, ONLY from a list printed under a heading such as \"Ingredients\", \"Contents\" or \"Composition\",\n  in printed order, including \"may contain\" / allergen statements. Never from the product name or front artwork.\n\"storage\": array of printed instructions on HOW TO STORE the product (temperature, dry place, refrigeration, after\n  opening). Warnings and usage directions are not storage.\n\"net_weight\": {{\"value\":\"\",\"unit\":\"\"}} printed net weight or volume.\n\"dimensions\": {{\"height\":\"\",\"width\":\"\",\"depth\":\"\",\"unit\":\"\"}} only if printed as measurements.\n\"shade\": array, the colour or shade name of a cosmetic or coloured product.\n\"flavour\": array, taste of a food, drink, supplement or oral-care product.\n\"fragrance\": array, scent name of a cosmetic, cleaning or home product (or \"fragrance free\").\n\"claims\": array of at most 8 short printed claims.\n\"pack_size\": printed count (e.g. \"4 pack\", \"60 capsules\").\n\"application_area\": printed body area or place of use.\n\"packaging_type\": bottle, jar, tube, box, pouch, bag, can or blister, only if the packaging is visible.\n\"packaging_material\": only if printed.\n\"other_specs\": array of at most 8 other printed facts (age suitability, material, strength, country of origin).\n\"serving_size\": {{\"value\":\"\",\"unit\":\"\"}}, \"per_100g\": {{nutrient: value with unit}}, \"per_serving\": {{...}} only from a\n  printed nutrition table."

REPO = '/workspace/models/Qwen3-VL-32B-Instruct'
MAX_IMAGES, MAX_NEW, SIDE = 4, 1500, 32
TARGET, MIN_PIXELS, MAX_PIXELS = 2304*32*32, 256*32*32, 2560*32*32
quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4', bnb_4bit_use_double_quant=True,
                           bnb_4bit_compute_dtype=torch.bfloat16, llm_int8_skip_modules=['visual', 'model.visual', 'lm_head'])
model = Qwen3VLForConditionalGeneration.from_pretrained(REPO, dtype=torch.bfloat16, device_map={'': 0},
                                                        attn_implementation='sdpa', quantization_config=quant).eval()
processor = AutoProcessor.from_pretrained(REPO)
processor.image_processor.size = {'shortest_edge': MIN_PIXELS, 'longest_edge': MAX_PIXELS}
print(f'loaded after {(time.time()-T0)/60:.1f} min, {torch.cuda.memory_allocated()/1e9:.1f} GB used')

def load_image(path, scale):
    im = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    f = (TARGET * scale / (im.width * im.height)) ** 0.5
    return im.resize([max(SIDE, round(x * f / SIDE) * SIDE) for x in im.size], Image.LANCZOS)

def parse(text):
    m = re.search(r'\{.*\}', text, re.S)
    try:
        out = json.loads(m.group(0)) if m else None
        return out if isinstance(out, dict) else None
    except json.JSONDecodeError:
        return None

def read_one(p, scale):
    pics = [load_image(IMG[f], scale) for f in p['images'][:MAX_IMAGES]]
    content = [{'type': 'image'} for _ in pics] + [{'type': 'text', 'text': PROMPT.format(name=p['name'])}]
    text = processor.apply_chat_template([{'role': 'user', 'content': content}], tokenize=False, add_generation_prompt=True)
    inputs = processor(text=[text], images=pics, return_tensors='pt').to('cuda')
    with torch.inference_mode():
        gen = model.generate(**inputs, max_new_tokens=MAX_NEW, do_sample=False)
    new = gen[:, inputs.input_ids.shape[1]:]
    return processor.batch_decode(new, skip_special_tokens=True)[0], new.shape[1], len(pics)

done = {json.loads(l)['id'] for l in open(OUT)} if os.path.exists(OUT) else set()
todo = [p for p in products if p['id'] not in done]
bad = 0
for k, p in enumerate(todo, 1):
    t = time.time()
    for scale in (1.0, 0.6, 0.35):                 # smaller photos only if memory runs out
        try:
            text, n_new, n_img = read_one(p, scale)
            break
        except torch.cuda.OutOfMemoryError:
            gc.collect(); torch.cuda.empty_cache()
            if scale == 0.35:
                raise
    out = parse(text)
    rec = {'id': p['id'], 'n_images': n_img, 'tokens': int(n_new), 'scale': scale, 'seconds': round(time.time() - t, 1),
           'peak_gb': round(torch.cuda.max_memory_allocated()/1e9, 1), 'out': out}
    if out is None:
        rec['raw'] = text; bad += 1
    with open(OUT, 'a') as f:
        f.write(json.dumps(rec) + '\n')
    if k <= 3:
        print(p['name'], '->', text[:400], flush=True)
    assert not (k == 5 and bad >= 4), 'Output is unreadable (possible 4-bit/float16 problem): stopped to save GPU hours'
    if k % 10 == 0 or k == len(todo):
        left = (time.time() - T0) / 60
        print(f"{k}/{len(todo)}  last {rec['seconds']}s  peak {rec['peak_gb']} GB  unparsed {bad}  {left:.0f} min so far", flush=True)
recs = [json.loads(l) for l in open(OUT)]
print('DONE', len(recs), 'of', len(products), '| unparsed', sum(r['out'] is None for r in recs),
      '| mean s', round(sum(r['seconds'] for r in recs) / len(recs), 1), '| minutes', round((time.time() - T0) / 60, 1))