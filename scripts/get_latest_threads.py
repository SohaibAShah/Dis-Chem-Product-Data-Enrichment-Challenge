import re

with open("/mnt/c/Users/ASUS/.gemini/antigravity/brain/8065d0e0-3e40-4ce7-b2c7-7d86839cf58a/.system_generated/logs/transcript.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        if '"step_index":49' in line:
            # find all thread links
            links = re.findall(r'https://zindi\.world/competitions/dischem-product-data-entichment-challenge/discussions/\d+', line)
            print("Found discussion thread links:", set(links))
