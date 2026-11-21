import pandas as pd
import json

df_t = pd.read_csv("template.csv")
for idx, row in df_t.iterrows():
    aid = row["article_id"]
    p_name = row["online_name"]
    print(f"\n--- AID {aid}: {p_name} ---")
    if pd.notna(row["product_specifications"]):
        specs = json.loads(row["product_specifications"])
        if specs.get("application_area"):
            print(f"  application_area: {specs['application_area']}")
        if specs.get("packaging_material"):
            print(f"  packaging_material: {specs['packaging_material']}")
        if specs.get("other"):
            print(f"  other: {specs['other']}")
    if pd.notna(row["variant_attributes"]):
        var = json.loads(row["variant_attributes"])
        if var.get("shade"):
            print(f"  shade: {var['shade']}")
        if var.get("fragrance"):
            print(f"  fragrance: {var['fragrance']}")
        if var.get("flavour"):
            print(f"  flavour: {var['flavour']}")
        if var.get("other"):
            print(f"  var_other: {var['other']}")
