import json

path = "/mnt/c/Users/ASUS/.gemini/antigravity/brain/8065d0e0-3e40-4ce7-b2c7-7d86839cf58a/browser_sandbox/outputs/step_12.json"
with open(path, "r", encoding="utf-8") as f:
    d = json.load(f)

text = d.get("value", {}).get("text", "")
idx = text.find("dhruval30")
if idx != -1:
    print(text[idx-50:idx+1500])
else:
    print("dhruval30 not found in step_12.json")
