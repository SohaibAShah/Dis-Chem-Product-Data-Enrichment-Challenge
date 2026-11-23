import pandas as pd
import json

df_v5 = pd.read_csv("submissions/submission_v5_cross_catalog_crlf_bom.csv")
v5_va = df_v5['variant_attributes'].apply(json.loads)

shade_cnt = sum(1 for v in v5_va if v.get('shade'))
flavour_cnt = sum(1 for v in v5_va if v.get('flavour'))
frag_cnt = sum(1 for v in v5_va if v.get('fragrance'))
other_cnt = sum(1 for v in v5_va if v.get('other'))

print(f"V5 variant_attributes counts:")
print(f"  shade: {shade_cnt}")
print(f"  flavour: {flavour_cnt}")
print(f"  fragrance: {frag_cnt}")
print(f"  other: {other_cnt}")
