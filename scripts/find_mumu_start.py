import json

path = "/mnt/c/Users/ASUS/.gemini/antigravity/brain/8065d0e0-3e40-4ce7-b2c7-7d86839cf58a/browser_sandbox/outputs/step_12.json"
with open(path, "r", encoding="utf-8") as f:
    data = json.load(f)

text = data.get("value", {}).get("text", "")
idx = text.find("0.5969")
if idx != -1:
    # search backwards for where this section starts
    start = max(0, idx - 4000)
    print(text[start:idx+500])
