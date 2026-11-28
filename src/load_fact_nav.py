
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
    # 1. Read cleaned NAV dataset
    nav_df = pd.read_csv(
        "data/processed/nav_history_cleaned.csv"
    )

    nav_df["date"] = pd.to_datetime(
        nav_df["date"]
    ).dt.normalize()

    # 2. Get fund ID mapping
    fund_map = pd.read_sql(
        "SELECT fund_id, amfi_code FROM dim_fund",
        engine
    )

    # 3. Get date key mapping
    date_map = pd.read_sql(
        "SELECT date_key, full_date FROM dim_date",
        engine
    )

    # IMPORTANT: Convert database dates into datetime
    date_map["full_date"] = pd.to_datetime(
        date_map["full_date"]
    ).dt.normalize()

    # 4. Match fund IDs
    nav_df = nav_df.merge(
        fund_map,
        on="amfi_code",
        how="left",
        validate="many_to_one"
    )

    # 5. Match date keys
    nav_df = nav_df.merge(
        date_map,
        left_on="date",
        right_on="full_date",
        how="left",
        validate="many_to_one"
    )

    # 6. Check missing mappings
    if nav_df["fund_id"].isna().any():
        raise ValueError(
            "Some AMFI codes have no matching fund ID."
        )

    if nav_df["date_key"].isna().any():
        raise ValueError(
            "Some NAV dates have no matching date key."
        )

    # 7. Prepare final fact table
    fact_nav = nav_df[
        ["fund_id", "date_key", "nav"]
    ].copy()

    fact_nav["fund_id"] = fact_nav["fund_id"].astype(int)
    fact_nav["date_key"] = fact_nav["date_key"].astype(int)

    # 8. Insert into MySQL
    with engine.begin() as connection:

        existing_count = connection.execute(
            text("SELECT COUNT(*) FROM fact_nav")
        ).scalar()

        if existing_count > 0:
            print(
                f"fact_nav already contains {existing_count} rows."
            )
            print("No data inserted to avoid duplicates.")

        else:
            fact_nav.to_sql(
                name="fact_nav",
                con=connection,
                if_exists="append",
                index=False,
                chunksize=5000
            )

            print("NAV data loaded successfully!")
            print("Total NAV records:", len(fact_nav))
            print("Unique funds:", fact_nav["fund_id"].nunique())
            print("Missing mappings:", 0)

except Exception as error:
    print("NAV loading failed:", error)

finally:
    engine.dispose()
