import json

with open("/mnt/c/Users/ASUS/.gemini/antigravity/brain/8065d0e0-3e40-4ce7-b2c7-7d86839cf58a/browser_sandbox/outputs/step_12.json") as f:
    d = json.load(f)

text = d.get("value", {}).get("text", "")
idx = text.find("safe assembly")
if idx != -1:
    print(text[idx-200:idx+2500])
