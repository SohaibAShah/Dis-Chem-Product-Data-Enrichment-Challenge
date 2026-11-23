import pandas as pd
import json

df_v5 = pd.read_csv("submissions/submission_v5_cross_catalog_crlf_bom.csv")
test_df = pd.read_csv("Test_Masked.csv")

# Let's inspect nutritional information in V5
v5_nut = df_v5['nutritional_information'].apply(json.loads)
nut_filled = [i for i, n in enumerate(v5_nut) if n.get('per_100g')]
print(f"Products with per_100g in V5: {len(nut_filled)}")

nut_both = [i for i, n in enumerate(v5_nut) if n.get('per_100g') and n.get('per_serving')]
print(f"Products with BOTH per_100g and per_serving in V5: {len(nut_both)}")

nut_only_100 = [i for i, n in enumerate(v5_nut) if n.get('per_100g') and not n.get('per_serving')]
print(f"Products with ONLY per_100g in V5: {len(nut_only_100)}")

# Let's check serving_size for those with per_100g
has_serving_size = [i for i, n in enumerate(v5_nut) if n.get('serving_size', {}).get('value')]
print(f"Products with serving_size in V5: {len(has_serving_size)}")

# Let's check product_specifications in V5
v5_specs = df_v5['product_specifications'].apply(json.loads)
specs_pack_size = [i for i, s in enumerate(v5_specs) if s.get('pack_size', {}).get('value')]
print(f"Products with pack_size in V5: {len(specs_pack_size)}")

specs_app_area = [i for i, s in enumerate(v5_specs) if s.get('application_area')]
print(f"Products with application_area in V5: {len(specs_app_area)}")

specs_pkg_type = [i for i, s in enumerate(v5_specs) if s.get('packaging_type')]
print(f"Products with packaging_type in V5: {len(specs_pkg_type)}")

specs_pkg_mat = [i for i, s in enumerate(v5_specs) if s.get('packaging_material')]
print(f"Products with packaging_material in V5: {len(specs_pkg_mat)}")

specs_other = [i for i, s in enumerate(v5_specs) if s.get('other')]
print(f"Products with other specs in V5: {len(specs_other)}")
