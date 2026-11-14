import pandas as pd
df = pd.read_csv("unlabelled_data.csv")
purity = df[df["Product Name"].str.contains("Purity.*110ml", case=False, na=False)]
print(f"Found {len(purity)} Purity 110ml products:")
for idx, r in purity.iterrows():
    print(f"\n--- {r['record_id']} : {r['Product Name']} ---")
    print("Short:", str(r['Short Description'])[:150])
    print("Desc:", str(r['Product Description'])[:150])
    print("Specs:", str(r['Specifications'])[:150])
