import json

path = "/mnt/c/Users/ASUS/.gemini/antigravity/brain/8065d0e0-3e40-4ce7-b2c7-7d86839cf58a/browser_sandbox/outputs/step_18.json"
with open(path, "r", encoding="utf-8") as f:
    d = json.load(f)
print(d.keys())
print(d.get("action"))
print(str(d)[:1000])
