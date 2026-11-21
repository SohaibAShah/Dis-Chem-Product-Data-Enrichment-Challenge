import pandas as pd
import json

df_v4 = pd.read_csv("submissions/submission_v4_masterpiece_crlf_bom.csv").set_index("article_id")
target_aids = [449449, 159635]
for aid in target_aids:
    print(f"\nAID {aid}:")
    print("  product_specifications:", df_v4.loc[aid, "product_specifications"])
    print("  nutritional_information:", df_v4.loc[aid, "nutritional_information"])
