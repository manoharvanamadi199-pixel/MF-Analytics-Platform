
import pandas as pd

file_path = "C:\\Users\\MANOHAR VANAMADI\\OneDrive\\Desktop\\MF-Analytics-Platform\\data\\raw\\1788499983024-b042c300-01_fund_master.csv"

df = pd.read_csv(file_path)

print("\n========== FUND MASTER ==========")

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

# Explore unique values
for col in df.select_dtypes(include="object").columns:
    print(f"\nUnique values in {col}:")
    print(df[col].nunique())
