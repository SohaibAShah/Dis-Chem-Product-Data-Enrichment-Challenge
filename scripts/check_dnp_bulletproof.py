import pandas as pd
import json

test_df = pd.read_csv('Test_Masked.csv')
test_df['record_id'] = test_df['record_id'].astype(int)
test_df = test_df.set_index('record_id')

df_bp = pd.read_csv('submissions/submission_top10_bulletproof_crlf_bom.csv').set_index('article_id')
df_good = pd.read_csv('submissions/submission_rank_jumper_crlf_bom.csv').set_index('article_id')

print("Checking do_not_predict_fields violations in submission_top10_bulletproof...")
violations = []
for aid in df_bp.index:
    if aid in test_df.index:
        dnp_raw = test_df.loc[aid, 'do_not_predict_fields']
        if pd.notna(dnp_raw) and dnp_raw:
            try:
                dnp_list = json.loads(dnp_raw)
            except:
                dnp_list = []
            
            # Check what fields are in dnp_list
            for field in dnp_list:
                if field in df_bp.columns:
                    val = df_bp.loc[aid, field]
                    # check if val is not empty
                    # empty values:
                    # text: ""
                    # list: "[]"
                    # dict: empty scaffold
                    is_empty = False
                    if val in ["", "[]"]:
                        is_empty = True
                    elif val == '{"shade": [], "flavour": [], "fragrance": [], "other": []}':
                        is_empty = True
                    elif val == '{"pack_size": {"value": "", "unit": ""}, "application_area": [], "packaging_type": "", "packaging_material": [], "other": []}':
                        is_empty = True
                    elif val == '{"value": "", "unit": ""}':
                        is_empty = True
                    elif val == '{"height": "", "width": "", "depth": "", "unit": ""}':
                        is_empty = True
                    elif val == '{"serving_size": {"value": "", "unit": ""}, "per_100g": {}, "per_serving": {}}':
                        is_empty = True
                        
                    if not is_empty:
                        violations.append((aid, field, val[:60]))

print(f"Total violations found: {len(violations)}")
for v in violations[:10]:
    print(" ", v)
