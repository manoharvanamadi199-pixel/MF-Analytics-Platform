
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
    # Read cleaned category inflows dataset
    df = pd.read_csv(
        "data/processed/category_inflows_cleaned.csv"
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
        validate="many_to_one"
    )

    # Check date mappings
    if df["date_key"].isna().any():
        raise ValueError("Missing category inflow date mappings.")

    # Prepare fact table
    fact_category = df[
        [
            "date_key",
            "category",
            "net_inflow_crore"
        ]
    ].copy()

    fact_category["date_key"] = (
        fact_category["date_key"].astype(int)
    )

    # Insert into MySQL
    with engine.begin() as connection:

        existing_count = connection.execute(
            text("SELECT COUNT(*) FROM fact_category_inflows")
        ).scalar()

        if existing_count > 0:
            print(
                f"Table already contains {existing_count} records."
            )
            print("No data inserted.")
        else:
            fact_category.to_sql(
                name="fact_category_inflows",
                con=connection,
                if_exists="append",
                index=False
            )

            print("Category inflow data loaded successfully!")
            print("Total records:", len(fact_category))
            print(
                "Unique categories:",
                fact_category["category"].nunique()
            )

except Exception as error:
    print("Category inflow loading failed:", error)

finally:
    engine.dispose()
