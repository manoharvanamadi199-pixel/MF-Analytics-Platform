
import pandas as pd

file_path = r"C:\Users\MANOHAR VANAMADI\OneDrive\Desktop\MF-Analytics-Platform\data\raw\1788499982117-e3d6ab98-09_portfolio_holdings (1).csv"

df = pd.read_csv(file_path)

print("\n========== PORTFOLIO HOLDINGS ==========")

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

print("\nHoldings Statistics:")
print(df.describe(include="all"))
