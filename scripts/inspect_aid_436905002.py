import pandas as pd
test_df = pd.read_csv("Test_Masked.csv").set_index("record_id")
r = test_df.loc[436905002]
print(r["Product Name"])
print(r["Specifications"])
print("do_not_predict_fields:", r["do_not_predict_fields"])
