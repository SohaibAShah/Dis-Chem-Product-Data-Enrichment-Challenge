import pandas as pd
import json
import re

sub_df = pd.read_csv("submissions/submission_safe_structured_crlf_bom.csv").set_index("article_id")
test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")

def infer_packaging(pname, cat=""):
    p = str(pname).lower()
    c = str(cat).lower()
    if any(k in p for k in ["shampoo", "conditioner", "body wash", "syrup", "mist", "lotion", "cleanser", "oil", "drops"]):
        return "Bottle"
    if any(k in p for k in ["cream", "scrub", "mask", "balm", "butter", "gel"]) and not "toothpaste" in p:
        return "Jar"
    if any(k in p for k in ["toothpaste", "tooth paste", "hand cream", "eye cream"]):
        return "Tube"
    if any(k in p for k in ["wipes", "refill", "pouch"]):
        return "Pouch"
    if any(k in p for k in ["spray", "aerosol", "deodorant body spray"]):
        return "Aerosol can"
    if "roll-on" in p or "roll on" in p:
        return "Roll-on"
    if any(k in p for k in ["perfume", "eau de parfum", "eau de toilette", "cologne"]):
        return "Bottle"
    if any(k in p for k in ["powder", "rusks", "granola", "cereal"]):
        return "Pouch" if "pouch" in p else "Box"
    if any(k in p for k in ["capsules", "tablets", "vitamins"]):
        return "Bottle"
    return ""

rec_pkg = 0
for art_id, row in sub_df.iterrows():
    ps = json.loads(row["product_specifications"])
    pt = ps.get("packaging_type", "")
    if not pt:
        if art_id in test_df.index:
            pname = test_df.loc[art_id, "Product Name"]
            inferred = infer_packaging(pname)
            if inferred:
                rec_pkg += 1
                if rec_pkg <= 10:
                    print(f"ID {art_id} | {pname[:40]} -> {inferred}")

print(f"Inferred packaging types: {rec_pkg} (out of 821 missing!)")
