import pandas as pd
df = pd.read_csv("template_input.csv")
print(df.iloc[13]["Product Description"])
