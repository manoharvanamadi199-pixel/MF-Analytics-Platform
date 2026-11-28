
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
    # Read cleaned performance dataset
    df = pd.read_csv(
        "data/processed/scheme_performance_cleaned.csv"
    )

    # Get fund ID mapping
    fund_map = pd.read_sql(
        "SELECT fund_id, amfi_code FROM dim_fund",
        engine
    )

    # Match fund IDs
    df = df.merge(
        fund_map,
        on="amfi_code",
        how="left",
        validate="one_to_one"
    )

    # Check missing mappings
    if df["fund_id"].isna().any():
        raise ValueError("Missing fund ID mappings found.")

    # Prepare fact performance table
    fact_performance = df[
        [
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
        ]
    ].copy()

    fact_performance["fund_id"] = (
        fact_performance["fund_id"].astype(int)
    )

    # Insert into MySQL
    with engine.begin() as connection:

        existing_count = connection.execute(
            text("SELECT COUNT(*) FROM fact_performance")
        ).scalar()

        if existing_count > 0:
            print(
                f"Table already contains {existing_count} records."
            )
            print("No data inserted.")
        else:
            fact_performance.to_sql(
                name="fact_performance",
                con=connection,
                if_exists="append",
                index=False,
                chunksize=1000
            )

            print("Performance data loaded successfully!")
            print("Total performance records:", len(fact_performance))
            print("Unique funds:", fact_performance["fund_id"].nunique())

except Exception as error:
    print("Performance loading failed:", error)

finally:
    engine.dispose()
