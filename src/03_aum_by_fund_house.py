
import pandas as pd

file_path = ""

df = pd.read_csv(file_path)

print("\n========== AUM BY FUND HOUSE ==========")

print("\nShape:")
print(df.shape)

print("\nColumns:")
print(df.columns.tolist())

print("\nData Types:")
print(df.dtypes)

print("\nFirst 5 Records:")
print(df.head())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nDuplicate Records:")
print(df.duplicated().sum())

print("\nAUM Summary:")
print(df.describe(include="all"))
