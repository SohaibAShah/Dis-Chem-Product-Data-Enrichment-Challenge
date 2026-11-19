import json, re

path = "/mnt/c/Users/ASUS/.gemini/antigravity/brain/8065d0e0-3e40-4ce7-b2c7-7d86839cf58a/browser_sandbox/outputs/step_12.json"
with open(path, "r", encoding="utf-8") as f:
    data = json.load(f)

text = data.get("value", {}).get("text", "")
idx = text.find("Dis-Chem Product Data Enrichment — a free-T4 journey")
if idx != -1:
    print(text[idx:idx+4000])
else:
    print("Not found by headline, searching for mumu666:")
    matches = [m.start() for m in re.finditer(r"mumu666", text)]
    for m in matches:
        print("Match at", m)
        print(text[m-100:m+500])
