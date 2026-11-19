import pandas as pd
import json

df = pd.read_csv("submissions/submission_bulletproof.csv")
test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")

def parse_weight_clean(val_str, unit_str, prod_name=""):
    if pd.isna(val_str) or not val_str:
        return None, None
    try:
        val = float(str(val_str).replace(",", "."))
    except (ValueError, TypeError):
        return None, None
        
    u_str = str(unit_str or "").lower().strip()
    
    # Identify unit
    unit = None
    if "kg" in u_str or "kilo" in u_str:
        unit = "kg"
    elif "mg" in u_str or "milli" in u_str:
        unit = "mg"
    elif "g" in u_str or "gram" in u_str:
        unit = "g"
        
    pname = str(prod_name).lower()
    
    # If no unit in unit_str, check if product name has e.g. "350g" or "1.8kg"
    if not unit:
        if "kg" in pname:
            unit = "kg"
        elif "g" in pname:
            unit = "g"
            
    if not unit:
        return None, None
        
    # Physical sanity check
    if unit == "kg":
        # If val is e.g. 100 for Solal vitamin pills, it's 100 pills, NOT 100 kg!
        if ("capsule" in pname or "tablet" in pname or "pack" in pname or "cream" in pname or "gel" in pname or "lotion" in pname) and val >= 5.0:
            return None, None # Reject absurd weights like 100kg vitamins or 109kg face cream
        if 0.01 <= val <= 25.0:
            return str(round(val, 3) if val != int(val) else int(val)), "kg"
            
    elif unit == "g":
        if 0.5 <= val <= 5000.0:
            return str(round(val, 1) if val != int(val) else int(val)), "g"
            
    elif unit == "mg":
        if 1.0 <= val <= 2000.0:
            return str(round(val, 1) if val != int(val) else int(val)), "mg"
            
    return None, None

acc = []
rej = []
for idx, row in df.iterrows():
    w_str = row["weight"]
    art_id = row["article_id"]
    if pd.notna(w_str) and w_str:
        w = json.loads(w_str)
        pname = test_df.loc[art_id, "Product Name"] if art_id in test_df.index else ""
        v, u = parse_weight_clean(w.get("value"), w.get("unit"), pname)
        if v and u:
            acc.append((art_id, pname, v, u))
        else:
            rej.append((art_id, pname, w.get("value"), w.get("unit")))

print("New Accepted count:", len(acc))
print("Sample newly accepted (10):")
for a in acc[:10]:
    print(" ", a)
print("\nNew Rejected count:", len(rej))
print("Sample rejected (first 10):")
for r in rej[:10]:
    print(" ", r)
