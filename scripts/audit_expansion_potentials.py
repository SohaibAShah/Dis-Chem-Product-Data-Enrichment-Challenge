import pandas as pd
import json
import re

test_df = pd.read_csv('Test_Masked.csv')
test_df['record_id'] = test_df['record_id'].astype(int)
test_df = test_df.set_index('record_id')

cur_sub = pd.read_csv('submissions/submission_v2_text_enhanced_crlf_bom.csv').set_index('article_id')

print("Analyzing expansion opportunities on top of 0.5377 baseline...")

# 1. Storage instruction opportunities
storage_candidates = 0
for aid in cur_sub.index:
    cur_storage = json.loads(cur_sub.loc[aid, 'storage_instructions'])
    if not cur_storage: # empty
        t_row = test_df.loc[aid]
        p_desc = str(t_row.get('Product Description', ''))
        s_desc = str(t_row.get('Short Description', ''))
        specs = str(t_row.get('Specifications', ''))
        combined = f"{s_desc} {p_desc} {specs}".lower()
        
        # Check for storage keywords
        if any(w in combined for w in ["store below", "cool, dry", "cool dry", "direct sunlight", "refrigerate", "keep out of reach"]):
            storage_candidates += 1

print(f"Products with explicit storage instructions in text currently left empty: {storage_candidates}")

# 2. Ingredient opportunities
ingredient_candidates = 0
for aid in cur_sub.index:
    cur_ing = json.loads(cur_sub.loc[aid, 'ingredient_information'])
    if not cur_ing: # empty
        t_row = test_df.loc[aid]
        dnp = str(t_row.get('do_not_predict_fields', ''))
        if "ingredient_information" not in dnp:
            p_desc = str(t_row.get('Product Description', ''))
            s_desc = str(t_row.get('Short Description', ''))
            specs = str(t_row.get('Specifications', ''))
            combined = f"{s_desc} {p_desc} {specs}".lower()
            if any(w in combined for w in ["ingredients:", "contains:", "active ingredients", "key ingredients"]):
                ingredient_candidates += 1

print(f"Products with explicit ingredient headers in text currently left empty: {ingredient_candidates}")
