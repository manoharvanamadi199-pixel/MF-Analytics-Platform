
import sqlite3
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, event, text


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data" / "processed"
DB_PATH = PROJECT_DIR / "bluestock_mf.db"

engine = create_engine(f"sqlite:///{DB_PATH.as_posix()}")


# Enable foreign-key enforcement on every SQLite connection
@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.close()


# --------------------------------------------------
# 2. LOAD CLEANED CSV FILES
# --------------------------------------------------

files = {
    "fund": "fund_master_cleaned.csv",
    "nav": "nav_history_cleaned.csv",
    "aum": "aum_by_fund_house_cleaned.csv",
    "sip": "monthly_sip_cleaned.csv",
    "category": "category_inflows_cleaned.csv",
    "folio": "industry_folio_count_cleaned.csv",
    "performance": "scheme_performance_cleaned.csv",
    "transactions": "investor_transactions_cleaned.csv",
    "holdings": "portfolio_holdings_cleaned.csv",
    "benchmark": "benchmark_indices_cleaned.csv"
}

data = {}

for key, filename in files.items():
    path = DATA_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing dataset: {path}")

    data[key] = pd.read_csv(path)
    print(f"Loaded {filename}: {len(data[key])} rows")


# --------------------------------------------------
# 3. PREVENT ACCIDENTAL DUPLICATE LOADING
# --------------------------------------------------

with engine.connect() as connection:
    existing_counts = connection.execute(text("""
        SELECT
            (SELECT COUNT(*) FROM dim_fund_house) +
            (SELECT COUNT(*) FROM dim_fund) +
            (SELECT COUNT(*) FROM dim_date) +
            (SELECT COUNT(*) FROM fact_nav) +
            (SELECT COUNT(*) FROM fact_transactions) +
            (SELECT COUNT(*) FROM fact_performance) +
            (SELECT COUNT(*) FROM fact_aum) +
            (SELECT COUNT(*) FROM fact_sip) +
            (SELECT COUNT(*) FROM fact_category_inflows) +
            (SELECT COUNT(*) FROM fact_folio_count) +
            (SELECT COUNT(*) FROM fact_holdings) +
            (SELECT COUNT(*) FROM fact_benchmark)
    """)).scalar()

if existing_counts > 0:
    raise RuntimeError(
        "SQLite tables already contain data. "
        "Stopping to prevent duplicate loading."
    )


# --------------------------------------------------
# 4. PREPARE FUND HOUSE AND FUND DIMENSIONS
# --------------------------------------------------

fund_master = data["fund"].copy()

fund_master["amfi_code"] = pd.to_numeric(
    fund_master["amfi_code"], errors="raise"
).astype(int)

fund_houses = sorted(
    fund_master["fund_house"].dropna().unique()
)

fund_house_df = pd.DataFrame({
    "fund_house_id": range(1, len(fund_houses) + 1),
    "fund_house": fund_houses
})

house_map = dict(zip(
    fund_house_df["fund_house"],
    fund_house_df["fund_house_id"]
))

fund_master["fund_house_id"] = (
    fund_master["fund_house"].map(house_map)
)

fund_master = fund_master.sort_values("amfi_code").reset_index(drop=True)

fund_master["fund_id"] = range(1, len(fund_master) + 1)

fund_map = dict(zip(
    fund_master["amfi_code"],
    fund_master["fund_id"]
))

dim_fund = fund_master[[
    "fund_id",
    "amfi_code",
    "fund_house_id",
    "scheme_name",
    "category",
    "sub_category",
    "plan",
    "launch_date",
    "benchmark",
    "expense_ratio_pct",
    "exit_load_pct",
    "min_sip_amount",
    "min_lumpsum_amount",
    "fund_manager",
    "risk_category",
    "sebi_category_code"
]].copy()


# --------------------------------------------------
# 5. CREATE DATE DIMENSION
# --------------------------------------------------

date_sources = [
    pd.to_datetime(data["nav"]["date"], errors="raise"),
    pd.to_datetime(data["aum"]["date"], errors="raise"),
    pd.to_datetime(data["sip"]["month"], errors="raise"),
    pd.to_datetime(data["category"]["month"], errors="raise"),
    pd.to_datetime(data["folio"]["month"], errors="raise"),
    pd.to_datetime(data["transactions"]["transaction_date"], errors="raise"),
    pd.to_datetime(data["holdings"]["portfolio_date"], errors="raise"),
    pd.to_datetime(data["benchmark"]["date"], errors="raise")
]

all_dates = pd.concat(date_sources, ignore_index=True)

unique_dates = pd.DatetimeIndex(
    all_dates.dt.normalize().drop_duplicates()
).sort_values()

dim_date = pd.DataFrame({
    "full_date": unique_dates
})

dim_date["date_key"] = (
    dim_date["full_date"].dt.strftime("%Y%m%d").astype(int)
)

dim_date["year"] = dim_date["full_date"].dt.year
dim_date["quarter"] = dim_date["full_date"].dt.quarter
dim_date["month"] = dim_date["full_date"].dt.month
dim_date["month_name"] = dim_date["full_date"].dt.month_name()
dim_date["day"] = dim_date["full_date"].dt.day
dim_date["day_of_week"] = dim_date["full_date"].dt.day_name()

date_map = dict(zip(
    dim_date["full_date"],
    dim_date["date_key"]
))

dim_date["full_date"] = dim_date["full_date"].dt.strftime("%Y-%m-%d")


def add_date_key(df, source_column):
    """Map a source date column to the date dimension."""

    result = df.copy()

    parsed_dates = pd.to_datetime(
        result[source_column], errors="raise"
    ).dt.normalize()

    result["date_key"] = parsed_dates.map(date_map)

    if result["date_key"].isna().any():
        raise ValueError(
            f"Unmapped dates found in {source_column}"
        )

    result["date_key"] = result["date_key"].astype(int)

    return result


def add_fund_id(df):
    """Map AMFI codes to SQLite fund IDs."""

    result = df.copy()

    result["amfi_code"] = pd.to_numeric(
        result["amfi_code"], errors="raise"
    ).astype(int)

    result["fund_id"] = result["amfi_code"].map(fund_map)

    if result["fund_id"].isna().any():
        raise ValueError("Unmapped AMFI codes found")

    result["fund_id"] = result["fund_id"].astype(int)

    return result


# --------------------------------------------------
# 6. PREPARE FACT TABLES
# --------------------------------------------------

# NAV
nav = add_fund_id(data["nav"])
nav = add_date_key(nav, "date")

fact_nav = nav[[
    "fund_id", "date_key", "nav"
]].copy()


# Transactions
transactions = add_fund_id(data["transactions"])
transactions = add_date_key(
    transactions, "transaction_date"
)

fact_transactions = transactions[[
    "investor_id",
    "fund_id",
    "date_key",
    "transaction_type",
    "amount_inr",
    "state",
    "city",
    "city_tier",
    "age_group",
    "gender",
    "annual_income_lakh",
    "payment_mode",
    "kyc_status"
]].copy()


# Performance
performance = add_fund_id(data["performance"])

performance["anomaly_flag"] = (
    performance["anomaly_flag"]
    .fillna(False)
    .astype(bool)
    .astype(int)
)

fact_performance = performance[[
    "fund_id",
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
    "morningstar_rating",
    "risk_grade",
    "anomaly_flag",
    "anomaly_notes"
]].copy()


# AUM
aum = data["aum"].copy()

aum["fund_house_id"] = aum["fund_house"].map(house_map)

if aum["fund_house_id"].isna().any():
    raise ValueError("Unmapped fund houses in AUM data")

aum = add_date_key(aum, "date")

fact_aum = aum[[
    "fund_house_id",
    "date_key",
    "aum_lakh_crore",
    "aum_crore",
    "num_schemes"
]].copy()


# SIP
sip = add_date_key(data["sip"], "month")

fact_sip = sip[[
    "date_key",
    "sip_inflow_crore",
    "active_sip_accounts_crore",
    "new_sip_accounts_lakh",
    "sip_aum_lakh_crore",
    "yoy_growth_pct"
]].copy()


# Category inflows
category = add_date_key(data["category"], "month")

fact_category = category[[
    "date_key",
    "category",
    "net_inflow_crore"
]].copy()


# Folio count
folio = add_date_key(data["folio"], "month")

fact_folio = folio[[
    "date_key",
    "total_folios_crore",
    "equity_folios_crore",
    "debt_folios_crore",
    "hybrid_folios_crore",
    "others_folios_crore"
]].copy()


# Holdings
holdings = add_fund_id(data["holdings"])
holdings = add_date_key(holdings, "portfolio_date")

fact_holdings = holdings[[
    "fund_id",
    "date_key",
    "stock_symbol",
    "stock_name",
    "sector",
    "weight_pct",
    "market_value_cr",
    "current_price_inr"
]].copy()


# Benchmark
benchmark = add_date_key(data["benchmark"], "date")

fact_benchmark = benchmark[[
    "date_key",
    "index_name",
    "close_value"
]].copy()


# --------------------------------------------------
# 7. LOAD DATA USING PANDAS TO_SQL
# --------------------------------------------------

tables = {
    "dim_fund_house": fund_house_df,
    "dim_fund": dim_fund,
    "dim_date": dim_date,
    "fact_nav": fact_nav,
    "fact_transactions": fact_transactions,
    "fact_performance": fact_performance,
    "fact_aum": fact_aum,
    "fact_sip": fact_sip,
    "fact_category_inflows": fact_category,
    "fact_folio_count": fact_folio,
    "fact_holdings": fact_holdings,
    "fact_benchmark": fact_benchmark
}

print("\nStarting SQLite data loading...")

with engine.begin() as connection:
    for table_name, dataframe in tables.items():

        dataframe.to_sql(
            name=table_name,
            con=connection,
            if_exists="append",
            index=False,
            chunksize=2000
        )

        print(
            f"{table_name}: "
            f"{len(dataframe)} records inserted"
        )


# --------------------------------------------------
# 8. VERIFY SQLITE RECORD COUNTS
# --------------------------------------------------

print("\nDATABASE VERIFICATION")

all_passed = True

with engine.connect() as connection:

    for table_name, dataframe in tables.items():

        actual_count = connection.execute(
            text(f"SELECT COUNT(*) FROM {table_name}")
        ).scalar()

        expected_count = len(dataframe)

        status = (
            "PASS" if actual_count == expected_count
            else "FAIL"
        )

        if status == "FAIL":
            all_passed = False

        print(
            f"{table_name}: "
            f"Expected={expected_count}, "
            f"Actual={actual_count}, "
            f"{status}"
        )

    fk_errors = connection.execute(
        text("PRAGMA foreign_key_check")
    ).fetchall()

    print("\nForeign key violations:", len(fk_errors))

    if fk_errors:
        all_passed = False
        print(fk_errors)

print("\nTotal records loaded:", sum(len(df) for df in tables.values()))

if not all_passed:
    raise RuntimeError("SQLite verification failed")

print("\nSUCCESS: All SQLite tables loaded and verified!")

engine.dispose()
