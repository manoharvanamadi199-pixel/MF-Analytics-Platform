
import pandas as pd

file_path = r"C:\Users\MANOHAR VANAMADI\OneDrive\Desktop\MF-Analytics-Platform\data\raw\1788499980509-304c1255-08_investor_transactions.csv"

df = pd.read_csv(file_path)

print("\n========== TRANSACTIONS ==========")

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

print("\nTransaction Statistics:")
print(df.describe(include="all"))
