import pandas as pd
test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")
if 50858 in test_df.index:
    row = test_df.loc[50858]
    print("Product Name:", row.get("Product Name"))
    print("VOLUME:", row.get("VOLUME"), row.get("T_VOLUME_UNIT"))
    print("WEIGHT:", row.get("T_WEIGHT_UNIT"))
    print("Description:", row.get("Product Description"))
