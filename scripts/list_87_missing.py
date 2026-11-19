import json

with open('scripts/missing_desc_products.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

for idx, it in enumerate(items):
    print(f"{idx+1}. ID: {it['article_id']} | Name: {it['product_name']} | Brand: {it['brand']} | Dept: {it['department']} | Cat: {it['category']}")
