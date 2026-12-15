"""Build the Kaggle notebook and its private data zip for re-reading the text-heavy products."""
import json, os, sys, zipfile, io
sys.path[:0] = ['.', 'scripts']
import pandas as pd
import score_vlm_probe as s

user = sys.argv[1]
src_dir = f'/mnt/c/Users/{user}/Downloads/dischem_colab'
out_dir = f'/mnt/c/Users/{user}/Downloads/dischem_kaggle'
os.makedirs(out_dir, exist_ok=True)

test = pd.read_csv('Test_Masked.csv')
names = test.set_index('record_id')['Product Name'].to_dict()
recs = {r['id']: r['out'] for r in map(json.loads, open('cache/vlm_test_qwen7b_v2.jsonl'))}
sel = [i for i, o in recs.items() if i in names and any(s.facts(o, names[i])[k] for k in ('ingredients', 'storage', 'nutrition'))]
seen = {r['id'] for r in map(json.loads, open('cache/vlm_probe_qwen3vl_32b.jsonl'))}
sel.sort(key=lambda i: (i not in seen, i))            # products the 32B already read come first, for comparison

mapping = pd.read_excel(f'{src_dir}/image_mapping.xlsx').dropna()
mapping = mapping[mapping.record_id.isin(sel)].groupby('record_id').head(4)
products = [{'id': int(i), 'name': names[i],
             'images': [os.path.basename(p) for p in mapping[mapping.record_id == i].img_filename]} for i in sel]
want = {f for p in products for f in p['images']}
got = set()
with zipfile.ZipFile(f'{src_dir}/dischem_images_test_template.zip') as zin, \
        zipfile.ZipFile(f'{out_dir}/dischem_reread_data.zip', 'w', zipfile.ZIP_STORED) as zout:
    for n in zin.namelist():
        b = os.path.basename(n)
        if b in want and b not in got:
            zout.writestr(f'product_images/{b}', zin.read(n)); got.add(b)
    zout.writestr('products.json', json.dumps(products))
assert got == want, f'missing images: {len(want - got)}'
print(len(products), 'products', len(want), 'images', sum(i in seen for i in sel), 'also read by 32B')

probe = [''.join(c['source']) for c in json.load(open('notebooks/dischem_vlm_probe.ipynb'))['cells'] if c['cell_type'] == 'code']
prompt = next(c for c in probe if c.startswith('PROMPT'))

md = """# Dis-Chem: re-read the text-heavy test products (Qwen3-VL-8B, 4-bit, second T4 only)
**Before Run:** Settings -> Accelerator **GPU T4 x2**, **Internet on**, and add your **private** dataset `dischem-reread`
(upload `dischem_reread_data.zip`; keep it private, competition data must not be shared).
Then **Save Version -> Save & Run All**. Only the **second** GPU is used (competition limit: one GPU). Result: `vlm_reread_8b4bit.jsonl` in Output."""

c1 = """import os
os.environ['CUDA_VISIBLE_DEVICES'] = '1'          # second T4 only; must be set before torch is imported
os.environ['HF_HOME'] = '/kaggle/tmp/hf'          # keep the model out of the saved output
!pip -q install -U 'transformers>=4.57,<5' accelerate 'bitsandbytes>=0.46'"""

c2 = """import gc, glob, json, re, time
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
hits = glob.glob('/kaggle/input/**/products.json', recursive=True)
assert hits, 'Add the private dataset made from dischem_reread_data.zip'
ROOT = os.path.dirname(hits[0])
IMG = {os.path.basename(p): p for p in glob.glob('/kaggle/input/**/*.*', recursive=True)}
products = json.load(open(hits[0]))
missing = [f for p in products for f in p['images'] if f not in IMG]
assert not missing, f'{len(missing)} photos missing, e.g. {missing[:3]}'
print(len(products), 'products')
OUT = '/kaggle/working/vlm_reread_8b4bit.jsonl'"""

c4 = """REPO = 'Qwen/Qwen3-VL-8B-Instruct'
MAX_IMAGES, MAX_NEW, SIDE = 4, 1500, 32
TARGET, MIN_PIXELS, MAX_PIXELS = 2304*32*32, 256*32*32, 2560*32*32
quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4', bnb_4bit_use_double_quant=True,
                           bnb_4bit_compute_dtype=torch.float16, llm_int8_skip_modules=['visual', 'model.visual', 'lm_head'])
model = Qwen3VLForConditionalGeneration.from_pretrained(REPO, dtype=torch.float16, device_map={'': 0},
                                                        attn_implementation='sdpa', quantization_config=quant).eval()
processor = AutoProcessor.from_pretrained(REPO)
processor.image_processor.size = {'shortest_edge': MIN_PIXELS, 'longest_edge': MAX_PIXELS}
print(f'loaded after {(time.time()-T0)/60:.1f} min, {torch.cuda.memory_allocated()/1e9:.1f} GB used')

def load_image(path, scale):
    im = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    f = (TARGET * scale / (im.width * im.height)) ** 0.5
    return im.resize([max(SIDE, round(x * f / SIDE) * SIDE) for x in im.size], Image.LANCZOS)

def parse(text):
    m = re.search(r'\\{.*\\}', text, re.S)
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
    return processor.batch_decode(new, skip_special_tokens=True)[0], new.shape[1], len(pics)"""

c5 = """done = {json.loads(l)['id'] for l in open(OUT)} if os.path.exists(OUT) else set()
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
        f.write(json.dumps(rec) + '\\n')
    if k <= 3:
        print(p['name'], '->', text[:400], flush=True)
    assert not (k == 5 and bad >= 4), 'Output is unreadable (possible 4-bit/float16 problem): stopped to save GPU hours'
    if k % 10 == 0 or k == len(todo):
        left = (time.time() - T0) / 60
        print(f"{k}/{len(todo)}  last {rec['seconds']}s  peak {rec['peak_gb']} GB  unparsed {bad}  {left:.0f} min so far", flush=True)
recs = [json.loads(l) for l in open(OUT)]
print('DONE', len(recs), 'of', len(products), '| unparsed', sum(r['out'] is None for r in recs),
      '| mean s', round(sum(r['seconds'] for r in recs) / len(recs), 1), '| minutes', round((time.time() - T0) / 60, 1))"""

cell = lambda kind, src: {'cell_type': kind, 'metadata': {}, 'source': src.splitlines(True),
                          **({'outputs': [], 'execution_count': None} if kind == 'code' else {})}
nb = {'cells': [cell('markdown', md)] + [cell('code', c) for c in (c1, c2, prompt, c4, c5)],
      'metadata': {'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}},
      'nbformat': 4, 'nbformat_minor': 5}
for p in ('notebooks/dischem_kaggle_reread.ipynb', f'{out_dir}/dischem_kaggle_reread.ipynb'):
    json.dump(nb, open(p, 'w'), indent=1)
