
import os
import pandas as pd

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()

# MySQL connection
connection_url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database=os.getenv("DB_NAME")
)

engine = create_engine(connection_url)

try:
    # Read cleaned holdings dataset
    df = pd.read_csv(
        "data/processed/portfolio_holdings_cleaned.csv"
    )

    # Convert portfolio date
    df["portfolio_date"] = pd.to_datetime(
        df["portfolio_date"]
    ).dt.normalize()

    # Get fund ID mapping
    fund_map = pd.read_sql(
        "SELECT fund_id, amfi_code FROM dim_fund",
        engine
    )

    # Get date mapping
    date_map = pd.read_sql(
        "SELECT date_key, full_date FROM dim_date",
        engine
    )

    date_map["full_date"] = pd.to_datetime(
        date_map["full_date"]
    ).dt.normalize()

    # Map fund IDs
    df = df.merge(
        fund_map,
        on="amfi_code",
        how="left",
        validate="many_to_one"
    )

    # Map date keys
    df = df.merge(
        date_map,
        left_on="portfolio_date",
        right_on="full_date",
        how="left",
        validate="many_to_one"
    )

    # Validate mappings
    if df["fund_id"].isna().any():
        raise ValueError("Missing fund ID mappings.")

    if df["date_key"].isna().any():
        raise ValueError("Missing portfolio date mappings.")

    # Prepare fact holdings table
    fact_holdings = df[
        [
            "fund_id",
            "date_key",
            "stock_symbol",
            "stock_name",
            "sector",
            "weight_pct",
            "market_value_cr",
            "current_price_inr"
        ]
    ].copy()

    fact_holdings["fund_id"] = (
        fact_holdings["fund_id"].astype(int)
    )

    fact_holdings["date_key"] = (
        fact_holdings["date_key"].astype(int)
    )

    # Insert into MySQL
    with engine.begin() as connection:

        existing_count = connection.execute(
            text("SELECT COUNT(*) FROM fact_holdings")
        ).scalar()

        if existing_count > 0:
            print(
                f"Table already contains {existing_count} records."
            )
            print("No data inserted.")
        else:
            fact_holdings.to_sql(
                name="fact_holdings",
                con=connection,
                if_exists="append",
                index=False,
                chunksize=1000
            )

            print("Holdings data loaded successfully!")
            print("Total holdings records:", len(fact_holdings))
            print(
                "Unique funds:",
                fact_holdings["fund_id"].nunique()
            )

except Exception as error:
    print("Holdings loading failed:", error)

finally:
    engine.dispose()
