import json, glob

for fpath in sorted(glob.glob("/mnt/c/Users/ASUS/.gemini/antigravity/brain/8065d0e0-3e40-4ce7-b2c7-7d86839cf58a/browser_sandbox/outputs/*.json")):
    try:
        with open(fpath, "r", encoding="utf-8") as f:
            d = json.load(f)
        txt = json.dumps(d)
        if "6EyhWef3" in txt or "wV3SbNSS" in txt or "narrowed it down" in txt:
            print("FOUND IN:", fpath)
            idx = txt.find("narrowed it down")
            print(txt[max(0, idx-100):min(len(txt), idx+500)])
    except Exception:
        pass
