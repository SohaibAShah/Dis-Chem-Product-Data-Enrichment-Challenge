import json

with open("/mnt/c/Users/ASUS/.gemini/antigravity/brain/1e667cd6-e811-43d3-9317-340a829442a5/.system_generated/logs/transcript.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        data = json.loads(line)
        if data.get("step_index") in [494, 495, 496, 498]:
            print(f"Step {data.get('step_index')}:")
            print(data.get("content"))
