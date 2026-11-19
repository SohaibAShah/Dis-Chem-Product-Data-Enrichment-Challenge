import pandas as pd

df = pd.read_csv('Test_Masked.csv')
print('Total rows:', len(df))
print('Short Description NaN count:', df['Short Description'].isna().sum())
print('Product Description NaN count:', df['Product Description'].isna().sum())
print('Both NaN count:', (df['Short Description'].isna() & df['Product Description'].isna()).sum())
