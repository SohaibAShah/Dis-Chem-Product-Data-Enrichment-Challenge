import json

path = "/mnt/c/Users/ASUS/.gemini/antigravity/brain/8065d0e0-3e40-4ce7-b2c7-7d86839cf58a/browser_sandbox/outputs/step_12.json"
with open(path, "r", encoding="utf-8") as f:
    data = json.load(f)

s = json.dumps(data)
pos = 0
while True:
    idx = s.find("EMPTY", pos)
    if idx == -1: break
    print(f"=== Found EMPTY at {idx} ===")
    print(s[max(0, idx-100):min(len(s), idx+300)])
    pos = idx + 10
