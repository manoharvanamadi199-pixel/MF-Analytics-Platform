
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
    # Read cleaned benchmark dataset
    df = pd.read_csv(
        "data/processed/benchmark_indices_cleaned.csv"
    )

    # Convert date column
    df["date"] = pd.to_datetime(
        df["date"]
    ).dt.normalize()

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
        left_on="date",
        right_on="full_date",
        how="left",
        validate="many_to_one"
    )

    # Validate date mappings
    if df["date_key"].isna().any():
        raise ValueError("Missing benchmark date mappings.")

    # Prepare benchmark fact table
    fact_benchmark = df[
        [
            "date_key",
            "index_name",
            "close_value"
        ]
    ].copy()

    fact_benchmark["date_key"] = (
        fact_benchmark["date_key"].astype(int)
    )

    # Insert into MySQL
    with engine.begin() as connection:

        existing_count = connection.execute(
            text("SELECT COUNT(*) FROM fact_benchmark")
        ).scalar()

        if existing_count > 0:
            print(
                f"Table already contains {existing_count} records."
            )
            print("No data inserted.")
        else:
            fact_benchmark.to_sql(
                name="fact_benchmark",
                con=connection,
                if_exists="append",
                index=False,
                chunksize=2000
            )

            print("Benchmark data loaded successfully!")
            print("Total benchmark records:", len(fact_benchmark))
            print(
                "Unique benchmark indices:",
                fact_benchmark["index_name"].nunique()
            )

except Exception as error:
    print("Benchmark loading failed:", error)

finally:
    engine.dispose()
