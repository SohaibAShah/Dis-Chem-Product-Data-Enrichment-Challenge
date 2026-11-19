import pandas as pd
import json

df = pd.read_csv("submissions/submission_bulletproof.csv")
print("=== INSPECTING NUTRITIONAL INFORMATION ===")
for idx, row in df.iterrows():
    nut_str = row["nutritional_information"]
    art_id = row["article_id"]
    if pd.notna(nut_str) and nut_str:
        try:
            n = json.loads(nut_str)
            p100 = n.get("per_100g", {})
            pserv = n.get("per_serving", {})
            ss = n.get("serving_size", {})
            print(f"ID {art_id}: SS={ss}")
            print(f"  per_100g keys: {list(p100.keys())}")
            print(f"  per_serving keys: {list(pserv.keys())}")
            # check non-numeric
            for k, v in list(p100.items()) + list(pserv.items()):
                if not isinstance(v, (int, float)):
                    print(f"  NON-NUMERIC: {k} = {v}")
        except Exception as e:
            print(f"ERROR: {art_id} {e}")
