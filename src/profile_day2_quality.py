
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

def get_csv(pattern):
    files = list(RAW_DIR.glob(pattern))
    if not files:
        raise FileNotFoundError(pattern)
    return pd.read_csv(files[0])

# 1. NAV History
nav = get_csv("*nav_history.csv")
nav["date"] = pd.to_datetime(nav["date"], errors="coerce")

print("\n===== NAV HISTORY =====")
print("Invalid dates:", nav["date"].isna().sum())
print("Duplicate scheme/date:",
      nav.duplicated(["amfi_code", "date"]).sum())
print("NAV <= 0:", (nav["nav"] <= 0).sum())

# 2. Investor Transactions
txn = get_csv("*investor_transactions.csv")
txn["transaction_date"] = pd.to_datetime(
    txn["transaction_date"], errors="coerce"
)

print("\n===== INVESTOR TRANSACTIONS =====")
print("Invalid dates:", txn["transaction_date"].isna().sum())
print("Duplicate full rows:", txn.duplicated().sum())
print("Invalid amounts:", (txn["amount_inr"] <= 0).sum())
print("Transaction types:")
print(txn["transaction_type"].value_counts(dropna=False))
print("KYC statuses:")
print(txn["kyc_status"].value_counts(dropna=False))

# 3. Scheme Performance
performance = get_csv("*scheme_performance.csv")

return_columns = [
    "return_1yr_pct",
    "return_3yr_pct",
    "return_5yr_pct",
    "benchmark_3yr_pct",
    "alpha",
    "beta",
    "sharpe_ratio",
    "sortino_ratio",
    "std_dev_ann_pct",
    "max_drawdown_pct"
]

print("\n===== SCHEME PERFORMANCE =====")

for col in return_columns:
    values = pd.to_numeric(performance[col], errors="coerce")
    print(
        col,
        "| Non-numeric:", values.isna().sum(),
        "| Min:", values.min(),
        "| Max:", values.max()
    )

expense = performance["expense_ratio_pct"]
print("Expense ratios outside 0.1%–2.5%:",
      ((expense < 0.1) | (expense > 2.5)).sum())

# 4. Monthly SIP
sip = get_csv("*monthly_sip_inflows.csv")

print("\n===== MONTHLY SIP =====")
print("Missing YoY growth:", sip["yoy_growth_pct"].isna().sum())
print("Months with missing YoY:")
print(sip.loc[sip["yoy_growth_pct"].isna(), "month"].tolist())

# 5. Check duplicate business keys
checks = [
    ("Fund Master", "*fund_master.csv", ["amfi_code"]),
    ("AUM", "*aum_by_fund_house.csv", ["date", "fund_house"]),
    ("Category Inflows", "*category_inflows.csv",
     ["month", "category"]),
    ("Folio Count", "*industry_folio_count.csv", ["month"]),
    ("Performance", "*scheme_performance.csv", ["amfi_code"]),
    ("Holdings", "*portfolio_holdings*.csv",
     ["amfi_code", "stock_symbol", "portfolio_date"]),
    ("Benchmark", "*benchmark_indices.csv",
     ["date", "index_name"])
]

print("\n===== DUPLICATE BUSINESS KEYS =====")

for name, pattern, keys in checks:
    df = get_csv(pattern)
    print(name, ":", df.duplicated(subset=keys).sum())

print("\nQUALITY PROFILING COMPLETED")
