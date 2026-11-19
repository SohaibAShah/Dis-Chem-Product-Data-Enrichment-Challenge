import pandas as pd
import json

df = pd.read_csv("submissions/submission_bulletproof.csv")
test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")

print("=== AUDITING ALL WEIGHT PREDICTIONS ===")
suspicious = 0
valid = 0
for idx, row in df.iterrows():
    w_str = row["weight"]
    art_id = row["article_id"]
    if pd.notna(w_str) and w_str:
        try:
            w = json.loads(w_str)
            val = w.get("value", "").strip()
            unit = w.get("unit", "").strip()
            if val:
                num = float(val)
                pname = test_df.loc[art_id, "Product Name"] if art_id in test_df.index else ""
                # Check suspicious: e.g. weight in kg > 15 kg for cosmetics/vitamins
                is_sus = False
                if unit.lower() in ["kg", "kilogram"] and num > 10:
                    is_sus = True
                if unit.lower() in ["g", "gram"] and num > 5000:
                    is_sus = True
                if not unit:
                    is_sus = True
                if is_sus:
                    print(f"SUSPICIOUS: ID {art_id} | {pname} | val={val} unit={unit}")
                    suspicious += 1
                else:
                    valid += 1
        except Exception as e:
            print(f"ERROR: {art_id} {e}")
            suspicious += 1

print(f"Summary: Valid={valid}, Suspicious={suspicious}")
