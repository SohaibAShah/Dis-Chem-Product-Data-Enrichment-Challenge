import pandas as pd
import json

df = pd.read_csv('submissions/submission_v2_text_enhanced_crlf_bom.csv')
ingredients = [json.loads(i) for i in df['ingredient_information'] if json.loads(i)]
print(f"Total existing non-empty ingredients: {len(ingredients)}")
print("Sample 15 existing ingredients:")
for i in ingredients[:15]:
    print(" ", i)
