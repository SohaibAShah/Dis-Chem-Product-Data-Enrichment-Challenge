import json
import pandas as pd
import re

test_df = pd.read_csv("Test_Masked.csv")
v5_df = pd.read_csv("submissions/submission_v5_cross_catalog_crlf_bom.csv")

with open("data/test_images_ocr.json", "r", encoding="utf-8") as f:
    ocr_data = json.load(f)

# Map record_id to test_df row
test_map = {str(row['record_id']): row for _, row in test_df.iterrows()}
v5_map = {str(row['article_id']): row for _, row in v5_df.iterrows()}

ing_candidates = []
nut_candidates = []

for record_id, img_list in ocr_data.items():
    combined_text = "\n".join([item.get('text', '') for item in img_list if isinstance(item, dict)])
    if not combined_text.strip():
        continue
    
    t_row = test_map.get(str(record_id))
    if t_row is None:
        continue
        
    do_not = t_row.get('do_not_predict_fields', '[]')
    
    text_lower = combined_text.lower()
    
    # Check ingredient candidates
    if "ingredient" in text_lower and "ingredient_information" not in do_not:
        v5_val = v5_map.get(str(record_id), {}).get('ingredient_information', '[]')
        ing_candidates.append({
            'record_id': record_id,
            'name': t_row.get('Product Name'),
            'brand': t_row.get('T_BRAND'),
            'v5_val': v5_val,
            'text': combined_text
        })
        
    # Check nutrition candidates
    if any(k in text_lower for k in ["typical values", "nutritional", "energy (kj)", "per 100g", "per 100 g"]) and "nutritional_information" not in do_not:
        v5_nut = v5_map.get(str(record_id), {}).get('nutritional_information', '{}')
        nut_candidates.append({
            'record_id': record_id,
            'name': t_row.get('Product Name'),
            'brand': t_row.get('T_BRAND'),
            'v5_nut': v5_nut,
            'text': combined_text
        })

print(f"Products with OCR mentioning ingredients (and not in do_not_predict): {len(ing_candidates)}")
print(f"Products with OCR mentioning nutrition (and not in do_not_predict): {len(nut_candidates)}")

# Check how many of these are currently empty in V5
empty_ing_in_v5 = [c for c in ing_candidates if c['v5_val'] == '[]' or pd.isna(c['v5_val'])]
empty_nut_in_v5 = [c for c in nut_candidates if c['v5_nut'] in ['{}', '{"serving_size":{"value":"","unit":""},"per_100g":{},"per_serving":{}}'] or pd.isna(c['v5_nut'])]

print(f"Ingredient candidates empty in V5: {len(empty_ing_in_v5)}")
print(f"Nutrition candidates empty in V5: {len(empty_nut_in_v5)}")

# Let's inspect 5 sample ingredient candidates empty in V5
print("\n--- SAMPLE INGREDIENT CANDIDATES ---")
for c in empty_ing_in_v5[:5]:
    print(f"\nID: {c['record_id']} | Product: {c['name']} | Brand: {c['brand']}")
    # print relevant lines
    lines = [line.strip() for line in c['text'].split('\n') if line.strip()]
    for i, line in enumerate(lines):
        if "ingredient" in line.lower():
            print("  Context:", " // ".join(lines[max(0, i-1):min(len(lines), i+6)]))
            break
