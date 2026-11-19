import json

path = "/mnt/c/Users/ASUS/.gemini/antigravity/brain/8065d0e0-3e40-4ce7-b2c7-7d86839cf58a/browser_sandbox/outputs/step_12.json"
with open(path, "r", encoding="utf-8") as f:
    data = json.load(f)

text = data.get("value", {}).get("text", "")
idx = text.find("mumu666")
# find the full post
print("Full post around mumu666:")
start = max(0, idx - 500)
end = min(len(text), idx + 8000)
print(text[start:end])
