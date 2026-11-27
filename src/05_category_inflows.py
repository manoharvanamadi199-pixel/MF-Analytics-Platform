
import pandas as pd

file_path = r"C:\Users\MANOHAR VANAMADI\OneDrive\Desktop\MF-Analytics-Platform\data\raw\1788499984721-4b860901-05_category_inflows.csv"

df = pd.read_csv(file_path)

print("\n========== CATEGORY INFLOWS ==========")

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

# Display unique categories
for col in df.select_dtypes(include="object").columns:
    print(f"\nUnique values in {col}:")
    print(df[col].unique())
