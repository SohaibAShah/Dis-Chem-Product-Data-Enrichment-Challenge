import json
import re
import pandas as pd

test_masked = pd.read_csv("Test_Masked.csv")
print(f"Total test records: {len(test_masked)}")

with open("data/test_images_ocr.json", "r", encoding="utf-8") as f:
    ocr_data = json.load(f)

print(f"Total OCR records: {len(ocr_data)}")

# Let's inspect some sample OCR records that contain ingredients or nutrition
ing_hits = []
nut_hits = []

for record_id, ocr_text in ocr_data.items():
    if not ocr_text:
        continue
    text_lower = ocr_text.lower()
    if "ingredient" in text_lower:
        ing_hits.append(record_id)
    if "nutrition" in text_lower or "energy" in text_lower or "typical values" in text_lower:
        nut_hits.append(record_id)

print(f"OCR records mentioning ingredients: {len(ing_hits)}")
print(f"OCR records mentioning nutrition: {len(nut_hits)}")
