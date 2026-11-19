import glob, json

for f in sorted(glob.glob("/mnt/c/Users/ASUS/.gemini/antigravity/brain/8065d0e0-3e40-4ce7-b2c7-7d86839cf58a/browser_sandbox/outputs/*.json")):
    with open(f) as fp:
        c = fp.read()
        if "36140" in c and "dhruval30" in c:
            print("Found in:", f)
            idx = c.find("dhruval30")
            print(c[idx-50:idx+1500])
