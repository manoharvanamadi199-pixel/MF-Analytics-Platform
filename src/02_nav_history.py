
import pandas as pd

# =====================================
# NAV HISTORY DATASET ANALYSIS
# =====================================

file_path = r"C:\Users\MANOHAR VANAMADI\OneDrive\Desktop\MF-Analytics-Platform\data\raw\1788499983331-4389156d-02_nav_history.csv"

# Load dataset
df = pd.read_csv(file_path)

print("\n========== NAV HISTORY ==========")

# Dataset shape
print("\nShape:")
print(df.shape)

# Original column names
print("\nOriginal Columns:")
print(df.columns.tolist())

# Clean column names
df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

print("\nCleaned Columns:")
print(df.columns.tolist())

# Data types
print("\nData Types:")
print(df.dtypes)

# First 5 records
print("\nFirst 5 Records:")
print(df.head())

# Missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Duplicate records
print("\nDuplicate Records:")
print(df.duplicated().sum())

# NAV statistics
print("\nNAV Statistics:")
print(df.describe(include="all"))

# Check unique schemes
print("\nNumber of Unique Schemes:")

# Find possible scheme code column
possible_columns = [
    "scheme_code",
    "scheme_id",
    "amfi_code",
    "code"
]

scheme_column = next(
    (col for col in possible_columns if col in df.columns),
    None
)

if scheme_column:
    print(df[scheme_column].nunique())
else:
    print("Scheme code column not found!")
    print("Available columns:", df.columns.tolist())

print("\nNAV HISTORY ANALYSIS COMPLETED!")
