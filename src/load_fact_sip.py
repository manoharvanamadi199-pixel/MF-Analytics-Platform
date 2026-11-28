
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
    # Read cleaned SIP dataset
    df = pd.read_csv(
        "data/processed/monthly_sip_cleaned.csv"
    )

    # Convert month to first day of month
    df["month"] = (
        pd.to_datetime(df["month"])
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    # Get date mapping
    date_map = pd.read_sql(
        "SELECT date_key, full_date FROM dim_date",
        engine
    )

    date_map["full_date"] = pd.to_datetime(
        date_map["full_date"]
    ).dt.normalize()

    # Match date keys
    df = df.merge(
        date_map,
        left_on="month",
        right_on="full_date",
        how="left",
        validate="one_to_one"
    )

    # Validate mappings
    if df["date_key"].isna().any():
        raise ValueError("Missing SIP date mappings.")

    # Prepare fact SIP table
    fact_sip = df[
        [
            "date_key",
            "sip_inflow_crore",
            "active_sip_accounts_crore",
            "new_sip_accounts_lakh",
            "sip_aum_lakh_crore",
            "yoy_growth_pct"
        ]
    ].copy()

    fact_sip["date_key"] = fact_sip["date_key"].astype(int)

    # Insert into MySQL
    with engine.begin() as connection:

        existing_count = connection.execute(
            text("SELECT COUNT(*) FROM fact_sip")
        ).scalar()

        if existing_count > 0:
            print(
                f"Table already contains {existing_count} records."
            )
            print("No data inserted.")
        else:
            fact_sip.to_sql(
                name="fact_sip",
                con=connection,
                if_exists="append",
                index=False
            )

            print("SIP data loaded successfully!")
            print("Total SIP records:", len(fact_sip))
            print(
                "Missing YoY growth values:",
                fact_sip["yoy_growth_pct"].isna().sum()
            )

except Exception as error:
    print("SIP loading failed:", error)

finally:
    engine.dispose()
