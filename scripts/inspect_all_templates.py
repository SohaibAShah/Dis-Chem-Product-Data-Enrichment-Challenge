import pandas as pd
import json

inp_df = pd.read_csv("template_input.csv")
out_df = pd.read_csv("template.csv")

for i in range(len(inp_df)):
    row_in = inp_df.iloc[i]
    row_out = out_df.iloc[i]
    print(f"\n{'='*70}")
    print(f"EXAMPLE {i+1} | ID: {row_in['record_id']} | Category: {row_in['category_group']} | Brand: {row_in['T_BRAND']}")
    print(f"INPUT Product Name: {row_in['Product Name']}")
    print(f"INPUT Short Desc: {str(row_in['Short Description'])[:100]}...")
    print(f"INPUT Specs: {str(row_in['Specifications'])[:150]}...")
    print(f"INPUT Nutrition: {str(row_in['Nutritional Information'])[:100]}...")
    print(f"INPUT DNP: {row_in['do_not_predict_fields']}")
    print("-" * 50)
    for col in out_df.columns:
        if col != "article_id" and pd.notna(row_out[col]):
            print(f"  OUTPUT {col}: {row_out[col]}")
