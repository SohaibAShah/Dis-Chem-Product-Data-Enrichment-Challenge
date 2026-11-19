import pandas as pd
import json
import re

sub_df = pd.read_csv("submissions/submission_safe_structured_crlf_bom.csv").set_index("article_id")
test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")

pack_size_regex = re.compile(r'\b(\d+(?:[.,]\d+)?)\s*(ml|millilitre|g|gram|kg|kilogram|l|litre|pack|tablets?|capsules?|pieces?|sachets?|wipes)\b', re.IGNORECASE)

recovered = 0
for art_id, row in sub_df.iterrows():
    ps = json.loads(row["product_specifications"])
    pz = ps.get("pack_size", {})
    if not pz.get("value"):
        if art_id in test_df.index:
            t_row = test_df.loc[art_id]
            pname = str(t_row.get("Product Name", ""))
            m = pack_size_regex.search(pname)
            if m:
                recovered += 1
                if recovered <= 10:
                    print(f"ID {art_id} | {pname} -> {m.group(1)} {m.group(2)}")

print(f"Recovered pack sizes from Product Name: {recovered} (out of 394 missing!)")
