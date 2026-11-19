import json

path = "/mnt/c/Users/ASUS/.gemini/antigravity/brain/8065d0e0-3e40-4ce7-b2c7-7d86839cf58a/browser_sandbox/outputs/step_12.json"
with open(path, "r", encoding="utf-8") as f:
    data = json.load(f)

text = data.get("value", {}).get("text", "")
print("Text length:", len(text))
# Find where the post body starts
if "mumu666" in text:
    idx = text.find("mumu666")
    print(text[idx:idx+4000])
else:
    print(text[:3000])
