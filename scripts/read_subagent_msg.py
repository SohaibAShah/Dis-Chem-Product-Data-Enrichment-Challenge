import json

with open("/mnt/c/Users/ASUS/.gemini/antigravity/brain/1e667cd6-e811-43d3-9317-340a829442a5/.system_generated/logs/transcript.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        if "8065d0e0" in line or "Fuze5k" in line:
            data = json.loads(line)
            print("Step:", data.get("step_index"), "Source:", data.get("source"), "Type:", data.get("type"))
            txt = str(data.get("content", ""))
            if len(txt) > 500:
                print(txt[:500] + "... [truncated]")
            else:
                print(txt)
            print("-" * 50)
