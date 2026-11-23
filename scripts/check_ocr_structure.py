import json

with open("data/test_images_ocr.json", "r", encoding="utf-8") as f:
    ocr_data = json.load(f)

first_key = list(ocr_data.keys())[0]
print(f"Key: {first_key}, Type: {type(ocr_data[first_key])}")
if isinstance(ocr_data[first_key], list):
    print(f"Number of items: {len(ocr_data[first_key])}")
    print("Sample item:", ocr_data[first_key][0] if ocr_data[first_key] else None)
else:
    print("Sample value:", ocr_data[first_key][:200])
