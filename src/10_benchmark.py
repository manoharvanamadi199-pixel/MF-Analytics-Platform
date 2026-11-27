
import pandas as pd

file_path = r"C:\Users\MANOHAR VANAMADI\OneDrive\Desktop\MF-Analytics-Platform\data\raw\1788499982615-f9647ab2-10_benchmark_indices.csv"

df = pd.read_csv(file_path)

print("\n========== BENCHMARK DATA ==========")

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

print("\nBenchmark Statistics:")
print(df.describe(include="all"))
