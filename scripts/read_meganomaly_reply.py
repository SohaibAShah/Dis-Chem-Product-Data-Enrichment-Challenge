import json

with open("/mnt/c/Users/ASUS/.gemini/antigravity/brain/8065d0e0-3e40-4ce7-b2c7-7d86839cf58a/browser_sandbox/outputs/step_37.json", "r", encoding="utf-8") as f:
    d = json.load(f)

txt = json.dumps(d)
idx = txt.find("dhruval30")
if idx != -1:
    print(txt[idx:idx+3000])
