import json

with open('scripts/missing_desc_products.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

print(f"Loaded {len(items)} items missing descriptions.")

# Let's inspect the departments and categories represented
cats = {}
for it in items:
    cat = f"{it['department']} -> {it['category']}"
    cats[cat] = cats.get(cat, 0) + 1

for c, count in sorted(cats.items(), key=lambda x: x[1], reverse=True)[:15]:
    print(f"  {c}: {count}")
