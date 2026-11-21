import pandas as pd
import json

files = [
    "submissions/submission_v4_masterpiece_crlf_bom.csv",
    "/mnt/c/Users/ASUS/Downloads/dischem_submission_v4_ready.csv",
    "/mnt/c/Users/ASUS/.gemini/antigravity/brain/1e667cd6-e811-43d3-9317-340a829442a5/browser_sandbox/uploads/dischem_submission_v4_ready.csv"
]

for p in files:
    print(f"\nVerifying {p}:")
    with open(p, "rb") as f:
        data = f.read()
    print("  Bytes:", len(data))
    print("  BOM present:", data.startswith(b"\xef\xbb\xbf"))
    print("  CRLF count:", data.count(b"\r\n"))
    lines = data.split(b"\r\n")
    print("  Line count:", len(lines))
    
    df = pd.read_csv(p)
    print("  Shape:", df.shape)
    print("  Any NaNs:", df.isna().sum().to_dict())
    print("  First article_id:", df.iloc[0]["article_id"])
    print("  Last article_id:", df.iloc[-1]["article_id"])
