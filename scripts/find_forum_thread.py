import json, glob

for fpath in glob.glob("/mnt/c/Users/ASUS/.gemini/antigravity/brain/8065d0e0-3e40-4ce7-b2c7-7d86839cf58a/browser_sandbox/outputs/*.json"):
    try:
        with open(fpath, "r", encoding="utf-8") as f:
            d = json.load(f)
        txt = json.dumps(d)
        if "unexpected" in txt.lower() or "36117" in txt:
            print("Found in:", fpath)
            # print snippets
            idx = 0
            while True:
                idx = txt.lower().find("unexpected", idx)
                if idx == -1: break
                print(txt[max(0, idx-100):min(len(txt), idx+200)])
                print("-" * 50)
                idx += 50
    except Exception as e:
        print(fpath, e)
