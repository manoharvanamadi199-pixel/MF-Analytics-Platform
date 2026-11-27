
import pandas as pd

file_path = r"C:\Users\MANOHAR VANAMADI\OneDrive\Desktop\MF-Analytics-Platform\data\raw\1788499985036-da4a0c4a-06_industry_folio_count.csv"

df = pd.read_csv(file_path)

print("\n========== FOLIO COUNT ==========")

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

print("\nFolio Statistics:")
print(df.describe(include="all"))
