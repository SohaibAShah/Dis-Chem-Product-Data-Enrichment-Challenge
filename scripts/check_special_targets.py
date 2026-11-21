import pandas as pd
import json

df_v4 = pd.read_csv("submissions/submission_v4_masterpiece_crlf_bom.csv").set_index("article_id")
target_aids = [292147003, 197483, 410192, 436905002, 325486]

for aid in target_aids:
    print(f"AID {aid}:")
    print("  ingredient_information:", df_v4.loc[aid, "ingredient_information"])
    print("  nutritional_information:", df_v4.loc[aid, "nutritional_information"])
    print("  product_specifications other:", json.loads(df_v4.loc[aid, "product_specifications"]).get("other"))
