
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

quality_reports = []


def load_csv(pattern):
    files = list(RAW_DIR.glob(pattern))

    if len(files) != 1:
        raise FileNotFoundError(
            f"Expected exactly one file for {pattern}, found {len(files)}"
        )

    return pd.read_csv(files[0]), files[0].name


def save_cleaned(name, df, source_name, original_rows, notes):
    output_path = PROCESSED_DIR / name
    df.to_csv(output_path, index=False)

    quality_reports.append({
        "dataset": name,
        "source_file": source_name,
        "source_rows": original_rows,
        "cleaned_rows": len(df),
        "removed_rows": original_rows - len(df),
        "notes": notes
    })

    print(
        f"{name}: {original_rows} -> {len(df)} rows saved"
    )


def parse_date(df, column):
    df[column] = pd.to_datetime(
        df[column], errors="coerce"
    )
    return df


def clean_text(df):
    for col in df.select_dtypes(include=["object", "str"]).columns:
        df[col] = df[col].apply(
            lambda x: x.strip() if isinstance(x, str) else x
        )
    return df


def numeric_columns(df, columns):
    for col in columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


# --------------------------------------------------
# 1. FUND MASTER
# --------------------------------------------------

df, source = load_csv("*fund_master.csv")
original = len(df)

df = clean_text(df)
df = parse_date(df, "launch_date")

df = df.dropna(subset=["amfi_code", "launch_date"])
df = df.drop_duplicates(subset=["amfi_code"])

df["amfi_code"] = df["amfi_code"].astype(int)

save_cleaned(
    "fund_master_cleaned.csv", df, source, original,
    "Parsed launch date, normalized text and removed duplicate AMFI codes"
)


# --------------------------------------------------
# 2. NAV HISTORY
# --------------------------------------------------

df, source = load_csv("*nav_history.csv")
original = len(df)

df = parse_date(df, "date")
df = numeric_columns(df, ["amfi_code", "nav"])

df = df.dropna(subset=["amfi_code", "date", "nav"])
df = df[(df["nav"] > 0) & (df["amfi_code"] > 0)]

df = df.drop_duplicates(
    subset=["amfi_code", "date"]
)

df["amfi_code"] = df["amfi_code"].astype(int)
df = df.sort_values(["amfi_code", "date"])

save_cleaned(
    "nav_history_cleaned.csv", df, source, original,
    "Parsed dates, validated positive NAV, sorted and removed duplicate scheme/date records; no holiday rows manufactured"
)


# --------------------------------------------------
# 3. AUM BY FUND HOUSE
# --------------------------------------------------

df, source = load_csv("*aum_by_fund_house.csv")
original = len(df)

df = clean_text(df)
df = parse_date(df, "date")

df = numeric_columns(
    df, ["aum_lakh_crore", "aum_crore", "num_schemes"]
)

df = df.dropna(
    subset=["date", "fund_house", "aum_lakh_crore",
            "aum_crore", "num_schemes"]
)

df = df.drop_duplicates(
    subset=["date", "fund_house"]
)

df = df.sort_values(["fund_house", "date"])

save_cleaned(
    "aum_by_fund_house_cleaned.csv", df, source, original,
    "Parsed dates, validated numeric columns and removed duplicate fund-house/date keys"
)


# --------------------------------------------------
# 4. MONTHLY SIP
# --------------------------------------------------

df, source = load_csv("*monthly_sip_inflows.csv")
original = len(df)

df = parse_date(
    df.assign(month=df["month"].astype(str) + "-01"),
    "month"
)

df["month"] = df["month"].dt.strftime("%Y-%m")

df = numeric_columns(
    df,
    [
        "sip_inflow_crore",
        "active_sip_accounts_crore",
        "new_sip_accounts_lakh",
        "sip_aum_lakh_crore",
        "yoy_growth_pct"
    ]
)

# Keep the first 12 months' missing YoY values as NULL.
df = df.dropna(subset=["month"])
df = df.drop_duplicates(subset=["month"])
df = df.sort_values("month")

save_cleaned(
    "monthly_sip_cleaned.csv", df, source, original,
    "Normalized month, validated numeric values and preserved legitimate missing YoY values"
)


# --------------------------------------------------
# 5. CATEGORY INFLOWS
# --------------------------------------------------

df, source = load_csv("*category_inflows.csv")
original = len(df)

df = clean_text(df)
df = parse_date(
    df.assign(month=df["month"].astype(str) + "-01"),
    "month"
)

df["month"] = df["month"].dt.strftime("%Y-%m")
df = numeric_columns(df, ["net_inflow_crore"])

df = df.dropna(
    subset=["month", "category", "net_inflow_crore"]
)

df = df.drop_duplicates(
    subset=["month", "category"]
)

save_cleaned(
    "category_inflows_cleaned.csv", df, source, original,
    "Normalized month, validated inflows and removed duplicate month/category keys"
)


# --------------------------------------------------
# 6. INDUSTRY FOLIO COUNT
# --------------------------------------------------

df, source = load_csv("*industry_folio_count.csv")
original = len(df)

df = parse_date(
    df.assign(month=df["month"].astype(str) + "-01"),
    "month"
)

df["month"] = df["month"].dt.strftime("%Y-%m")

folio_cols = [
    "total_folios_crore",
    "equity_folios_crore",
    "debt_folios_crore",
    "hybrid_folios_crore",
    "others_folios_crore"
]

df = numeric_columns(df, folio_cols)
df = df.dropna(subset=["month"] + folio_cols)
df = df.drop_duplicates(subset=["month"])

save_cleaned(
    "industry_folio_count_cleaned.csv", df, source, original,
    "Normalized month, validated folio metrics and removed duplicate months"
)


# --------------------------------------------------
# 7. SCHEME PERFORMANCE
# --------------------------------------------------

df, source = load_csv("*scheme_performance.csv")
original = len(df)

df = clean_text(df)

performance_cols = [
    "return_1yr_pct",
    "return_3yr_pct",
    "return_5yr_pct",
    "benchmark_3yr_pct",
    "alpha",
    "beta",
    "sharpe_ratio",
    "sortino_ratio",
    "std_dev_ann_pct",
    "max_drawdown_pct",
    "aum_crore",
    "expense_ratio_pct",
    "morningstar_rating"
]

df = numeric_columns(df, performance_cols)

df["anomaly_notes"] = ""

def add_flag(mask, message):
    df.loc[mask, "anomaly_notes"] = (
        df.loc[mask, "anomaly_notes"]
        .apply(lambda x: f"{x}; {message}" if x else message)
    )

expense_bad = (
    (df["expense_ratio_pct"] < 0.1) |
    (df["expense_ratio_pct"] > 2.5)
)
add_flag(expense_bad, "Expense ratio outside 0.1%-2.5%")

return_cols = [
    "return_1yr_pct",
    "return_3yr_pct",
    "return_5yr_pct",
    "benchmark_3yr_pct"
]

for col in return_cols:
    bad = (df[col] < -100) | (df[col] > 200)
    add_flag(bad, f"{col} outside review range")

drawdown_bad = (
    (df["max_drawdown_pct"] < -100) |
    (df["max_drawdown_pct"] > 0)
)
add_flag(drawdown_bad, "Invalid max drawdown range")

std_bad = df["std_dev_ann_pct"] < 0
add_flag(std_bad, "Negative standard deviation")

rating_bad = ~df["morningstar_rating"].between(1, 5)
add_flag(rating_bad, "Morningstar rating outside 1-5")

df["anomaly_flag"] = df["anomaly_notes"].ne("")

df = df.dropna(subset=["amfi_code"])
df = df.drop_duplicates(subset=["amfi_code"])

save_cleaned(
    "scheme_performance_cleaned.csv", df, source, original,
    f"Numeric validation and anomaly flags added; flagged records: {df['anomaly_flag'].sum()}"
)


# --------------------------------------------------
# 8. INVESTOR TRANSACTIONS
# --------------------------------------------------

df, source = load_csv("*investor_transactions.csv")
original = len(df)

df = clean_text(df)
df = parse_date(df, "transaction_date")

df = numeric_columns(
    df, ["amfi_code", "amount_inr", "annual_income_lakh"]
)

# Standardize known transaction labels.
transaction_map = {
    "sip": "SIP",
    "systematic investment plan": "SIP",
    "lumpsum": "Lumpsum",
    "lump sum": "Lumpsum",
    "lump-sum": "Lumpsum",
    "redemption": "Redemption"
}

df["transaction_type"] = (
    df["transaction_type"].str.lower().map(transaction_map)
    .fillna(df["transaction_type"])
)

kyc_map = {
    "verified": "Verified",
    "pending": "Pending"
}

df["kyc_status"] = (
    df["kyc_status"].str.lower().map(kyc_map)
    .fillna(df["kyc_status"])
)

df = df.dropna(
    subset=[
        "investor_id",
        "transaction_date",
        "amfi_code",
        "transaction_type",
        "amount_inr",
        "kyc_status"
    ]
)

df = df[
    (df["amount_inr"] > 0) &
    (df["amfi_code"] > 0)
]

df = df.sort_values("transaction_date")

save_cleaned(
    "investor_transactions_cleaned.csv", df, source, original,
    "Standardized transaction types and KYC labels; validated dates and positive amounts"
)


# --------------------------------------------------
# 9. PORTFOLIO HOLDINGS
# --------------------------------------------------

df, source = load_csv("*portfolio_holdings*.csv")
original = len(df)

df = clean_text(df)
df = parse_date(df, "portfolio_date")

df = numeric_columns(
    df,
    [
        "amfi_code",
        "weight_pct",
        "market_value_cr",
        "current_price_inr"
    ]
)

df = df.dropna(
    subset=[
        "amfi_code", "stock_symbol", "portfolio_date",
        "weight_pct", "market_value_cr", "current_price_inr"
    ]
)

df = df[
    (df["amfi_code"] > 0) &
    (df["weight_pct"] >= 0) &
    (df["market_value_cr"] >= 0) &
    (df["current_price_inr"] >= 0)
]

df = df.drop_duplicates(
    subset=["amfi_code", "stock_symbol", "portfolio_date"]
)

save_cleaned(
    "portfolio_holdings_cleaned.csv", df, source, original,
    "Parsed portfolio dates, validated numeric values and removed duplicate holding keys"
)


# --------------------------------------------------
# 10. BENCHMARK INDICES
# --------------------------------------------------

df, source = load_csv("*benchmark_indices.csv")
original = len(df)

df = clean_text(df)
df = parse_date(df, "date")
df = numeric_columns(df, ["close_value"])

df = df.dropna(
    subset=["date", "index_name", "close_value"]
)

df = df[df["close_value"] > 0]

df = df.drop_duplicates(
    subset=["date", "index_name"]
)

df = df.sort_values(["index_name", "date"])

save_cleaned(
    "benchmark_indices_cleaned.csv", df, source, original,
    "Parsed dates, validated positive closing values and removed duplicate index/date records"
)


# --------------------------------------------------
# DATA QUALITY REPORT
# --------------------------------------------------

report = pd.DataFrame(quality_reports)

report_path = PROCESSED_DIR / "day2_cleaning_report.csv"
report.to_csv(report_path, index=False)

print("\n" + "=" * 65)
print("DAY 2 CLEANING COMPLETED")
print("=" * 65)

print(report.to_string(index=False))
print("\nCleaning report:", report_path)
print("Cleaned files:", len(report))
