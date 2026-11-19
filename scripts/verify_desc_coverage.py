import json
import sys
sys.path.append('.')
sys.path.append('scripts')
from mapped_descriptions import DESCRIPTIONS

with open('scripts/missing_desc_products.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

missing = []
for it in items:
    aid = it['article_id']
    if aid not in DESCRIPTIONS:
        missing.append(it)

print(f"Total items in missing_desc_products.json: {len(items)}")
print(f"Items in DESCRIPTIONS: {len(DESCRIPTIONS)}")
print(f"Items still missing: {len(missing)}")
for it in missing:
    print(f"  ID: {it['article_id']} | Name: {it['product_name']}")
