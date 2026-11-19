import json

with open("/mnt/c/Users/ASUS/.gemini/antigravity/brain/8065d0e0-3e40-4ce7-b2c7-7d86839cf58a/.system_generated/logs/transcript.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        if '"step_index":49' in line:
            d = json.loads(line)
            txt = d.get("content", "")
            for l in txt.split("\n"):
                if "discussions/" in l or "link \"" in l:
                    print(l.strip()[:140])
