import pandas as pd
import json

test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")
v3_df = pd.read_csv("submissions/submission_v3_enhanced_crlf_bom.csv").set_index("article_id")

test_aids = [298856, 155819, 141147010, 22738, 61902, 428977]
for aid in test_aids:
    row = test_df.loc[aid]
    print(f"\n--- Article {aid} ---")
    print("online_name:", row.get("online_name"))
    print("T_WEIGHT_UNIT:", row.get("T_WEIGHT_UNIT"))
    print("do_not_predict_fields:", row.get("do_not_predict_fields"))
    specs = str(row.get("Specifications", ""))
    print("Specifications excerpt:", specs[:200])
    cur_v3 = v3_df.loc[aid, "weight"]
    print("V3 weight:", cur_v3)
