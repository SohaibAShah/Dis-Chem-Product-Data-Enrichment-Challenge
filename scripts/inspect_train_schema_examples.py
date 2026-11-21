import pandas as pd
import json

train_df = pd.read_csv("Train.csv")
print("Train shape:", train_df.shape)

# Let's inspect other attributes in product_specifications in Train
other_attrs = set()
for s in train_df["product_specifications"].dropna():
    try:
        d = json.loads(s)
        for item in d.get("other", []):
            if isinstance(item, dict) and "attribute" in item:
                other_attrs.add(item["attribute"])
    except:
        pass

print("\nAll 'other' attributes used in Train.csv product_specifications:")
for a in sorted(other_attrs):
    print(" ", a)

# Let's inspect variant_attributes in Train
var_keys = set()
for v in train_df["variant_attributes"].dropna():
    try:
        d = json.loads(v)
        for k in d.keys():
            var_keys.add(k)
    except:
        pass
print("\nAll keys in Train.csv variant_attributes:", var_keys)

# Let's check sample other items in Train
print("\nSample other items in Train:")
count = 0
for s in train_df["product_specifications"].dropna():
    try:
        d = json.loads(s)
        if d.get("other"):
            print(d["other"])
            count += 1
            if count >= 10:
                break
    except:
        pass
