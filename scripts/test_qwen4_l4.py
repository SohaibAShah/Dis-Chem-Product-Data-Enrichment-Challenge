"""Smoke test: check if Qwen/Qwen4-35B-A3B in 4-bit loads and runs on Colab L4 (24 GB)."""
import subprocess, sys, time
T0 = time.time()

subprocess.check_call([sys.executable, "-m", "pip", "-q", "install", "-U", "accelerate", "bitsandbytes"])
subprocess.check_call([sys.executable, "-m", "pip", "-q", "install", "-U", "git+https://github.com/huggingface/transformers.git"])

import torch, transformers
from PIL import Image
from transformers import AutoProcessor, AutoModelForImageTextToText, BitsAndBytesConfig

print("GPU:", torch.cuda.get_device_properties(0).name, round(torch.cuda.get_device_properties(0).total_memory / 1e9, 1), "GB")
print("transformers:", transformers.__version__)

REPO = "Qwen/Qwen4-35B-A3B"
quant = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_use_double_quant=True,
    bnb_4bit_compute_dtype=torch.bfloat16,
    llm_int8_skip_modules=["visual", "model.visual", "lm_head"],
)
model = AutoModelForImageTextToText.from_pretrained(
    REPO, torch_dtype=torch.bfloat16, device_map={"": 0}, attn_implementation="sdpa", quantization_config=quant
).eval()
processor = AutoProcessor.from_pretrained(REPO)
print(f"Loaded in {(time.time()-T0)/60:.1f} min | VRAM: {torch.cuda.memory_allocated()/1e9:.1f} GB")

im = Image.new("RGB", (512, 512), (255, 255, 255))
messages = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": "Reply with {\"ok\": true}"}]}]
text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
inputs = processor(text=[text], images=[im], return_tensors="pt").to("cuda")
with torch.inference_mode():
    out = model.generate(**inputs, max_new_tokens=32, do_sample=False)
print("Output:", processor.batch_decode(out[:, inputs.input_ids.shape[1]:], skip_special_tokens=True)[0])
print(f"Peak VRAM: {torch.cuda.max_memory_allocated()/1e9:.1f} GB")
