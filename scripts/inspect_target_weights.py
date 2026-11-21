import pandas as pd
import json

test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")
v3_df = pd.read_csv("submissions/submission_v3_enhanced_crlf_bom.csv").set_index("article_id")

target_aids = [389267, 450375, 167883006, 298856, 155819, 141147010, 22738, 61902, 428977, 77035003]

for aid in target_aids:
    if aid in test_df.index:
        r = test_df.loc[aid]
        print(f"\n--- AID {aid} ---")
        print(f"Product Name: {r.get('Product Name')}")
        print(f"Category: {r.get('T_CATEGORY')} | Dept: {r.get('T_DEPARTMENT')}")
        print(f"T_WEIGHT_UNIT: {r.get('T_WEIGHT_UNIT')}")
        print(f"V3 Weight: {v3_df.loc[aid, 'weight']}")
