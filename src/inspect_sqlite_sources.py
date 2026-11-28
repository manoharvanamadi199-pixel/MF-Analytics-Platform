
import pandas as pd
from pathlib import Path

project_dir = Path(__file__).resolve().parents[1]
data_dir = project_dir / "data" / "processed"

files = [
    "fund_master_cleaned.csv",
    "nav_history_cleaned.csv",
    "aum_by_fund_house_cleaned.csv",
    "monthly_sip_cleaned.csv",
    "category_inflows_cleaned.csv",
    "industry_folio_count_cleaned.csv",
    "scheme_performance_cleaned.csv",
    "investor_transactions_cleaned.csv",
    "portfolio_holdings_cleaned.csv",
    "benchmark_indices_cleaned.csv"
]

print("=" * 70)
print("SQLITE SOURCE DATASET INSPECTION")
print("=" * 70)

for filename in files:
    path = data_dir / filename

    if not path.exists():
        print(f"\nMISSING FILE: {filename}")
        continue

    df = pd.read_csv(path)

    print(f"\nDataset: {filename}")
    print("Shape:", df.shape)
    print("Columns:", list(df.columns))
    print("-" * 70)
