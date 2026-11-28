
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

patterns = [
    "*fund_master.csv",
    "*nav_history.csv",
    "*aum_by_fund_house.csv",
    "*monthly_sip_inflows.csv",
    "*category_inflows.csv",
    "*industry_folio_count.csv",
    "*scheme_performance.csv",
    "*investor_transactions.csv",
    "*portfolio_holdings*.csv",
    "*benchmark_indices.csv"
]

for pattern in patterns:
    files = list(RAW_DIR.glob(pattern))

    if not files:
        print(f"\nNOT FOUND: {pattern}")
        continue

    file_path = files[0]
    df = pd.read_csv(file_path)

    print("\n" + "=" * 65)
    print("FILE:", file_path.name)
    print("SHAPE:", df.shape)
    print("\nCOLUMNS:")
    print(df.columns.tolist())
    print("\nDATA TYPES:")
    print(df.dtypes)
    print("\nMISSING VALUES:")
    print(df.isnull().sum())
    print("\nSAMPLE RECORDS:")
    print(df.head(2).to_string(index=False))

print("\nDATASET INSPECTION COMPLETED")
