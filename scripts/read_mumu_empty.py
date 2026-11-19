import json

path = "/mnt/c/Users/ASUS/.gemini/antigravity/brain/8065d0e0-3e40-4ce7-b2c7-7d86839cf58a/browser_sandbox/outputs/step_12.json"
with open(path, "r", encoding="utf-8") as f:
    data = json.load(f)

text = data.get("value", {}).get("text", "")
idx = text.find("EMPTY =")
if idx != -1:
    print(text[idx:idx+1500])
else:
    # search for EMPTY
    idx2 = text.find("EMPTY")
    print(text[idx2:idx2+1000])
