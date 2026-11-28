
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
    # Read cleaned AUM dataset
    df = pd.read_csv(
        "data/processed/aum_by_fund_house_cleaned.csv"
    )

    df["date"] = pd.to_datetime(df["date"]).dt.normalize()

    # Get fund house mapping
    house_map = pd.read_sql(
        "SELECT fund_house_id, fund_house FROM dim_fund_house",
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

    # Map fund house IDs
    df = df.merge(
        house_map,
        on="fund_house",
        how="left",
        validate="many_to_one"
    )

    # Map date keys
    df = df.merge(
        date_map,
        left_on="date",
        right_on="full_date",
        how="left",
        validate="many_to_one"
    )

    # Validate mappings
    if df["fund_house_id"].isna().any():
        raise ValueError("Missing fund house mappings.")

    if df["date_key"].isna().any():
        raise ValueError("Missing date mappings.")

    # Prepare AUM fact table
    fact_aum = df[
        [
            "fund_house_id",
            "date_key",
            "aum_lakh_crore",
            "aum_crore",
            "num_schemes"
        ]
    ].copy()

    fact_aum["fund_house_id"] = (
        fact_aum["fund_house_id"].astype(int)
    )

    fact_aum["date_key"] = (
        fact_aum["date_key"].astype(int)
    )

    # Insert into MySQL
    with engine.begin() as connection:

        existing_count = connection.execute(
            text("SELECT COUNT(*) FROM fact_aum")
        ).scalar()

        if existing_count > 0:
            print(
                f"Table already contains {existing_count} records."
            )
            print("No data inserted.")
        else:
            fact_aum.to_sql(
                name="fact_aum",
                con=connection,
                if_exists="append",
                index=False
            )

            print("AUM data loaded successfully!")
            print("Total AUM records:", len(fact_aum))
            print(
                "Unique fund houses:",
                fact_aum["fund_house_id"].nunique()
            )

except Exception as error:
    print("AUM loading failed:", error)

finally:
    engine.dispose()
