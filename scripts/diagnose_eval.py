import pandas as pd
import json

pred_df = pd.read_csv("submissions/template_pred.csv")
ref_df = pd.read_csv("template.csv")
inp_df = pd.read_csv("template_input.csv")

print("=== WEIGHT COMPARISON ===")
for i in range(len(ref_df)):
    r_w = ref_df.iloc[i]["weight"]
    p_w = pred_df.iloc[i]["weight"]
    if pd.notna(r_w) or pd.notna(p_w):
        print(f"ID {ref_df.iloc[i]['article_id']}: Ref={r_w} | Pred={p_w}")

print("\n=== NUTRITION COMPARISON ===")
for i in range(len(ref_df)):
    r_n = ref_df.iloc[i]["nutritional_information"]
    p_n = pred_df.iloc[i]["nutritional_information"]
    if pd.notna(r_n) or pd.notna(p_n):
        print(f"ID {ref_df.iloc[i]['article_id']}:\n  Ref:  {r_n}\n  Pred: {p_n}")

print("\n=== VARIANT ATTRIBUTES COMPARISON ===")
for i in range(len(ref_df)):
    r_v = ref_df.iloc[i]["variant_attributes"]
    p_v = pred_df.iloc[i]["variant_attributes"]
    if pd.notna(r_v) or pd.notna(p_v):
        print(f"ID {ref_df.iloc[i]['article_id']}:\n  Ref:  {r_v}\n  Pred: {p_v}")
