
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
    # Read cleaned transactions
    df = pd.read_csv(
        "data/processed/investor_transactions_cleaned.csv"
    )

    # Convert transaction date
    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"]
    ).dt.normalize()

    # Get fund mapping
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

    # Match fund IDs
    df = df.merge(
        fund_map,
        on="amfi_code",
        how="left",
        validate="many_to_one"
    )

    # Match date keys
    df = df.merge(
        date_map,
        left_on="transaction_date",
        right_on="full_date",
        how="left",
        validate="many_to_one"
    )

    # Check missing mappings
    if df["fund_id"].isna().any():
        raise ValueError("Missing fund ID mappings found.")

    if df["date_key"].isna().any():
        raise ValueError("Missing date key mappings found.")

    # Prepare fact table
    fact_transactions = df[
        [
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
        ]
    ].copy()

    fact_transactions["fund_id"] = (
        fact_transactions["fund_id"].astype(int)
    )

    fact_transactions["date_key"] = (
        fact_transactions["date_key"].astype(int)
    )

    # Insert into MySQL
    with engine.begin() as connection:

        existing_count = connection.execute(
            text("SELECT COUNT(*) FROM fact_transactions")
        ).scalar()

        if existing_count > 0:
            print(
                f"Table already contains {existing_count} records."
            )
            print("No data inserted.")
        else:
            fact_transactions.to_sql(
                name="fact_transactions",
                con=connection,
                if_exists="append",
                index=False,
                chunksize=5000
            )

            print("Transactions loaded successfully!")
            print(
                "Total transaction records:",
                len(fact_transactions)
            )
            print(
                "Unique funds:",
                fact_transactions["fund_id"].nunique()
            )
            print("Missing mappings: 0")

except Exception as error:
    print("Transaction loading failed:", error)

finally:
    engine.dispose()
