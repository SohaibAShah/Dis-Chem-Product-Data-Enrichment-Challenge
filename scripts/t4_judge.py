"""Standalone T4 LLM-Judge benchmark comparing v17, v26, and v27 on differing Test_Masked rows."""
import json
import os
import random
import re
import subprocess
import sys
import time

T0 = time.time()

# Ensure bitsandbytes & recent transformers are available
subprocess.check_call([sys.executable, "-m", "pip", "-q", "install", "-U", "transformers>=4.49,<5", "accelerate", "bitsandbytes"])

import pandas as pd
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, set_seed

set_seed(42)
assert torch.cuda.is_available(), "No CUDA GPU found"
gpu = torch.cuda.get_device_properties(0)
print(f"GPU: {gpu.name} ({gpu.total_memory / 1e9:.1f} GB)", flush=True)

MODEL = "Qwen/Qwen2.5-7B-Instruct"
bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16)
model = AutoModelForCausalLM.from_pretrained(MODEL, quantization_config=bnb, device_map={"": 0}, attn_implementation="sdpa").eval()
tok = AutoTokenizer.from_pretrained(MODEL)
tok.padding_side = "left"
print(f"Model loaded | VRAM used: {torch.cuda.memory_allocated() / 1e9:.1f} GB", flush=True)

FIELDS = [
    "online_name", "short_description", "long_description",
    "ingredient_information", "storage_instructions", "variant_attributes",
    "product_specifications", "weight", "dimensions", "nutritional_information",
]

JUDGE_SYS = (
    "You are a strict product-data judge. Given a Source Record and a Prediction for one field, "
    "count semantic True Positives (TP: facts supported by the record), False Positives (FP: unsupported or wrong facts), "
    "and False Negatives (FN: clear facts in the record missing from the prediction). "
    "If the field is not supported by the record and the prediction is empty/null, return {\"tp\": 0, \"fp\": 0, \"fn\": 0}. "
    "Reply ONLY with valid JSON: {\"tp\": int, \"fp\": int, \"fn\": int}."
)


def judge_batch(prompts, batch_size=8):
    results = []
    for i in range(0, len(prompts), batch_size):
        batch = prompts[i:i + batch_size]
        texts = [
            tok.apply_chat_template(
                [{"role": "system", "content": JUDGE_SYS}, {"role": "user", "content": p}],
                tokenize=False, add_generation_prompt=True
            )
            for p in batch
        ]
        enc = tok(texts, return_tensors="pt", padding=True, truncation=True, max_length=2048).to("cuda")
        with torch.no_grad():
            out = model.generate(**enc, max_new_tokens=64, do_sample=False)
        gen = out[:, enc["input_ids"].shape[1]:]
        for txt in tok.batch_decode(gen, skip_special_tokens=True):
            m = re.search(r"\{.*?\}", txt, re.S)
            try:
                d = json.loads(m.group(0)) if m else {}
                results.append({"tp": int(d.get("tp", 0)), "fp": int(d.get("fp", 0)), "fn": int(d.get("fn", 0))})
            except Exception:
                results.append({"tp": 0, "fp": 0, "fn": 0})
    return results


def micro_f1(counts):
    tp = sum(c["tp"] for c in counts)
    fp = sum(c["fp"] for c in counts)
    fn = sum(c["fn"] for c in counts)
    return 1.0 if (2 * tp + fp + fn) == 0 else (2.0 * tp) / (2 * tp + fp + fn)


test_df = pd.read_csv("Test_Masked.csv", dtype=str).fillna("").set_index("record_id")
subs = {
    "v17": pd.read_csv("submission_v17_image_facts_crlf_bom.csv", dtype=str).fillna("").set_index("article_id"),
    "v26": pd.read_csv("submission_v26_reread32b_crlf_bom.csv", dtype=str).fillna("").set_index("article_id"),
    "v27": pd.read_csv("submission_v27_clean_recovery_crlf_bom.csv", dtype=str).fillna("").set_index("article_id"),
}

diff_26_27 = [aid for aid in test_df.index if any(subs["v26"].loc[aid, f] != subs["v27"].loc[aid, f] for f in FIELDS)]
diff_17_27 = [aid for aid in test_df.index if any(subs["v17"].loc[aid, f] != subs["v27"].loc[aid, f] for f in FIELDS)]
random.seed(42)
sample_ids = list(dict.fromkeys(diff_26_27[:30] + random.sample(diff_17_27, min(30, len(diff_17_27)))))
print(f"Evaluating {len(sample_ids)} differing rows across {len(FIELDS)} fields...", flush=True)

report = {}
for ver, df in subs.items():
    field_scores = {}
    for f in FIELDS:
        prompts = []
        for aid in sample_ids:
            src = test_df.loc[aid]
            rec = f"Name: {src['Product Name']}\nShort: {src['Short Description'][:500]}\nDesc: {src['Product Description'][:1200]}"
            prompts.append(f"Field: {f}\nSource Record:\n{rec}\n\nPrediction:\n{df.loc[aid, f]}")
        counts = judge_batch(prompts, batch_size=8)
        field_scores[f] = round(micro_f1(counts), 4)
    field_scores["MEAN"] = round(sum(field_scores.values()) / len(FIELDS), 4)
    report[ver] = field_scores
    print(f"{ver} MEAN={field_scores['MEAN']} | {field_scores}", flush=True)

with open("t4_judge_report.json", "w") as fp:
    json.dump({"sample_size": len(sample_ids), "elapsed_min": round((time.time() - T0) / 60, 1), "scores": report}, fp, indent=2)
print(f"Done in {(time.time() - T0) / 60:.1f} min", flush=True)
