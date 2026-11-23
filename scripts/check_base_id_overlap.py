import pandas as pd

unlab = pd.read_csv("unlabelled_data.csv", usecols=['record_id', 'Product Name', 'Specifications', 'Nutritional Information'])
test = pd.read_csv("Test_Masked.csv", usecols=['record_id', 'Product Name'])

def get_base_id(rid):
    s = str(rid).strip()
    return s[:6] if len(s) == 9 else s

unlab['base_id'] = unlab['record_id'].apply(get_base_id)
test['base_id'] = test['record_id'].apply(get_base_id)

unlab_base_map = set(unlab['base_id'])
matching_base = test[test['base_id'].isin(unlab_base_map)]
print(f"Test products sharing 6-digit parent base_id with unlabelled products: {len(matching_base)} / {len(test)}")
