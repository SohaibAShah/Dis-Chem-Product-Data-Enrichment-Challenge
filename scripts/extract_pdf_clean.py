import re
import zlib

with open("product_enrichment_guardrail.pdf", "rb") as f:
    content = f.read()

streams = re.findall(b"stream[\r\n]+(.*?)[\r\n]+endstream", content, re.DOTALL)
all_text = []

for s in streams:
    try:
        decompressed = zlib.decompress(s).decode("latin1", errors="ignore")
        # search for strings in ( ... )
        # in PDF, text is often in (text) Tj or [(t1) 12 (t2)] TJ
        parts = re.findall(r"\((.*?)\)", decompressed)
        for p in parts:
            p_clean = p.replace(r"\'", "'").replace(r"\"", '"').replace(r"\)", ")").replace(r"\(", "(")
            if any(c.isalnum() for c in p_clean):
                all_text.append(p_clean)
    except Exception:
        pass

out = " ".join(all_text)
# clean double spaces
out = re.sub(r"\s+", " ", out)
with open("scripts/guardrails_extracted.txt", "w", encoding="utf-8") as f:
    f.write(out)
print("Saved extracted text. Length:", len(out))
print("\nFirst 2000 chars:\n", out[:2000])
