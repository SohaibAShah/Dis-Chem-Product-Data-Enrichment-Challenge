import json

path = "/mnt/c/Users/ASUS/.gemini/antigravity/brain/8065d0e0-3e40-4ce7-b2c7-7d86839cf58a/browser_sandbox/outputs/step_12.json"
try:
    with open(path, "r", encoding="utf-8") as f:
        d = json.load(f)
    text = d.get("value", {}).get("text", "")
    print(f"Total characters in dump: {len(text)}")
    for line in text.split("\n"):
        line_clean = line.strip()
        if any(k in line_clean.lower() for k in ["unexpected", "scoring", "alerted", "fail", "score"]):
            print(line_clean[:140])
except Exception as e:
    print("Error:", e)
