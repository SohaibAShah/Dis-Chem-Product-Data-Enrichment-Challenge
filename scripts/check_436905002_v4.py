import pandas as pd
import json

df_v4 = pd.read_csv("submissions/submission_v4_masterpiece_crlf_bom.csv").set_index("article_id")
r = df_v4.loc[436905002]
print("Product specifications:", r["product_specifications"])
print("Variant attributes:", r["variant_attributes"])
print("Weight:", r["weight"])
print("Nutritional information:", r["nutritional_information"])
