
import os
import pandas as pd

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# Load database credentials
load_dotenv()

# Create MySQL connection
connection_url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database=os.getenv("DB_NAME")
)

engine = create_engine(connection_url)

# Load cleaned fund master dataset
file_path = "data/processed/fund_master_cleaned.csv"
fund_df = pd.read_csv(file_path)

try:
    # Load unique fund houses
    fund_house_df = (
        fund_df[["fund_house"]]
        .drop_duplicates()
        .sort_values("fund_house")
        .reset_index(drop=True)
    )

    fund_house_df.to_sql(
        name="dim_fund_house",
        con=engine,
        if_exists="append",
        index=False
    )

    print("Fund houses loaded:", len(fund_house_df))

    # Retrieve generated fund house IDs
    fund_house_map = pd.read_sql(
        "SELECT fund_house_id, fund_house FROM dim_fund_house",
        engine
    )

    # Map fund house IDs to fund master
    fund_df = fund_df.merge(
        fund_house_map,
        on="fund_house",
        how="left"
    )

    # Rename AMFI code to match database schema
    fund_df = fund_df.rename(
        columns={"amfi_code": "amfi_code"}
    )

    # Select columns matching dim_fund
    columns = [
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
    ]

    fund_df = fund_df[columns]

    # Load funds
    fund_df.to_sql(
        name="dim_fund",
        con=engine,
        if_exists="append",
        index=False
    )

    print("Funds loaded:", len(fund_df))

    print("\nDimension tables loaded successfully!")

except Exception as error:
    print("Loading failed:", error)

finally:
    engine.dispose()
