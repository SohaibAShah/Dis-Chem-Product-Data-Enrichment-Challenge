import os
import json
import pandas as pd
from google import genai
from google.genai import types

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    bashrc_path = os.path.expanduser("~/.bashrc")
    with open(bashrc_path) as f:
        for line in f:
            if line.startswith("export GEMINI_API_KEY="):
                api_key = line.split("=", 1)[1].strip().strip('"').strip("'")
                break

client = genai.Client(api_key=api_key)

inp_df = pd.read_csv("template_input.csv")
ex1 = inp_df.iloc[0].to_dict()

prompt = f"""You are an expert product data enrichment assistant for Dis-Chem Pharmacies.
Follow these rules strictly:
1. Online Name: Use the approved brand and product name with material variant, size or quantity.
2. Short Description: Give a concise summary of what the product is or does. Avoid bullets and do not repeat it as opening of long description.
3. Long Description: Start with full product name and what it is or is for. Add only useful supported details.
4. An accurate omission is better than a plausible invention. Never hallucinate facts.
5. If a field is in do_not_predict_fields, set its value to null.

Input Product Details:
- record_id: {ex1.get('record_id')}
- Product Name: {ex1.get('Product Name')}
- Short Description: {ex1.get('Short Description')}
- Product Description: {ex1.get('Product Description')}
- Specifications: {ex1.get('Specifications')}
- Nutritional Information: {ex1.get('Nutritional Information')}
- Category Group: {ex1.get('category_group')}
- Department: {ex1.get('T_DEPARTMENT')}
- Category: {ex1.get('T_CATEGORY')}
- Brand: {ex1.get('T_BRAND')}
- do_not_predict_fields: {ex1.get('do_not_predict_fields')}

Output a single valid JSON object with EXACTLY these top-level keys:
- "article_id": integer ({ex1.get('record_id')})
- "online_name": string
- "short_description": string
- "long_description": string
- "ingredient_information": array of strings or null
- "storage_instructions": array of strings or null
- "variant_attributes": {{"shade": [], "flavour": [], "fragrance": [], "other": []}} or null
- "product_specifications": {{"pack_size": {{"value": "", "unit": ""}}, "application_area": [], "packaging_type": "", "packaging_material": [], "other": [{{"attribute": "", "value": ""}}]}} or null
- "weight": {{"value": "", "unit": ""}} or null
- "dimensions": {{"height": "", "width": "", "depth": "", "unit": ""}} or null
- "nutritional_information": {{"serving_size": {{"value": "", "unit": ""}}, "per_100g": {{}}, "per_serving": {{}}}} or null
"""

print("Sending prompt to gemini-3.5-flash-lite...")
res = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        temperature=0.0
    )
)

print("\nModel Output:")
parsed = json.loads(res.text)
print(json.dumps(parsed, indent=2))

out_df = pd.read_csv("template.csv")
print("\nGround Truth in template.csv:")
for k, v in out_df.iloc[0].items():
    if pd.notna(v):
        print(f"  {k}: {v}")
