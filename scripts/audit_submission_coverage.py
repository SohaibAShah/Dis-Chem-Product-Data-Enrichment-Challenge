import pandas as pd
import json

df_v3 = pd.read_csv("submissions/submission_v3_enhanced_crlf_bom.csv")
df_v4 = pd.read_csv("submissions/submission_v4_masterpiece_crlf_bom.csv")

print("=== V3 vs V4 COVERAGE AUDIT ===")
cols = list(df_v3.columns)

for col in cols:
    if col == "article_id":
        continue
    
    # Check text emptiness
    if col in ["online_name", "short_description", "long_description"]:
        v3_empty = df_v3[col].isna().sum() + (df_v3[col].astype(str).str.strip() == "").sum()
        v4_empty = df_v4[col].isna().sum() + (df_v4[col].astype(str).str.strip() == "").sum()
        print(f"[{col}] Empty rows -> V3: {v3_empty}/1157, V4: {v4_empty}/1157")
    else:
        # JSON structured columns
        v3_non_empty = 0
        v4_non_empty = 0
        for idx in range(len(df_v3)):
            val3 = json.loads(df_v3.at[idx, col])
            val4 = json.loads(df_v4.at[idx, col])
            
            def is_not_empty(obj):
                if isinstance(obj, list):
                    return len(obj) > 0
                elif isinstance(obj, dict):
                    # Check if any nested leaf has a non-empty string or list
                    for k, v in obj.items():
                        if isinstance(v, dict):
                            if is_not_empty(v): return True
                        elif isinstance(v, list):
                            if len(v) > 0: return True
                        elif str(v).strip():
                            return True
                    return False
                return bool(obj)
            
            if is_not_empty(val3): v3_non_empty += 1
            if is_not_empty(val4): v4_non_empty += 1
            
        print(f"[{col}] Non-empty rows -> V3: {v3_non_empty}/1157, V4: {v4_non_empty}/1157 (+{v4_non_empty - v3_non_empty})")
