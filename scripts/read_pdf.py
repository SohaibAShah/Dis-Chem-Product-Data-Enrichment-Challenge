import re
import zlib

with open("product_enrichment_guardrail.pdf", "rb") as f:
    content = f.read()

# find streams
streams = re.findall(b"stream[\r\n]+(.*?)[\r\n]+endstream", content, re.DOTALL)
print(f"Found {len(streams)} streams")
extracted_text = []
for s in streams:
    try:
        decompressed = zlib.decompress(s)
        # extract text in parenthesis (text) Tj or TJ
        matches = re.findall(rb"\((.*?)\)", decompressed)
        for m in matches:
            t = m.decode("latin1", errors="ignore")
            if len(t.strip()) > 1 and not t.startswith("/"):
                extracted_text.append(t.strip())
    except Exception:
        pass

full_text = " ".join(extracted_text)
print("Extracted snippet:")
print(full_text[:3000])
