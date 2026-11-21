import pandas as pd
import json

df_v3 = pd.read_csv("submissions/submission_v3_enhanced_crlf_bom.csv").set_index("article_id")
target_aids = [221129001, 228205, 113787, 448387, 206639007, 49204, 197490, 22336, 436997]

for aid in target_aids:
    specs = json.loads(df_v3.loc[aid, "product_specifications"])
    print(f"AID {aid}: current application_area = {specs.get('application_area')}")
