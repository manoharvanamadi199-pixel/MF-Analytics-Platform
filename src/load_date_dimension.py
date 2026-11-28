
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

# Collect all dates from cleaned datasets
date_columns = {
    "nav_history_cleaned.csv": "date",
    "investor_transactions_cleaned.csv": "transaction_date",
    "aum_by_fund_house_cleaned.csv": "date",
    "monthly_sip_cleaned.csv": "month",
    "category_inflows_cleaned.csv": "month",
    "industry_folio_count_cleaned.csv": "month",
    "portfolio_holdings_cleaned.csv": "portfolio_date",
    "benchmark_indices_cleaned.csv": "date"
}

all_dates = []

try:
    for filename, column in date_columns.items():
        df = pd.read_csv(f"data/processed/{filename}")

        dates = pd.to_datetime(
            df[column],
            errors="coerce"
        ).dropna()

        # Monthly datasets use the first day of each month
        if column == "month":
            dates = dates.dt.to_period("M").dt.to_timestamp()

        all_dates.extend(dates.dt.normalize().tolist())

    # Remove duplicates and sort
    unique_dates = sorted(set(all_dates))

    # Build date dimension
    date_df = pd.DataFrame({"full_date": unique_dates})

    date_df["date_key"] = (
        date_df["full_date"].dt.strftime("%Y%m%d").astype(int)
    )
    date_df["year"] = date_df["full_date"].dt.year
    date_df["quarter"] = date_df["full_date"].dt.quarter
    date_df["month"] = date_df["full_date"].dt.month
    date_df["month_name"] = date_df["full_date"].dt.month_name()
    date_df["day"] = date_df["full_date"].dt.day
    date_df["day_of_week"] = date_df["full_date"].dt.day_name()

    # Match database column order
    date_df = date_df[
        [
            "date_key",
            "full_date",
            "year",
            "quarter",
            "month",
            "month_name",
            "day",
            "day_of_week"
        ]
    ]

    # Insert into MySQL
    with engine.begin() as connection:
        existing_count = connection.execute(
            text("SELECT COUNT(*) FROM dim_date")
        ).scalar()

        if existing_count > 0:
            print(
                f"dim_date already contains {existing_count} records. "
                "No records inserted."
            )
        else:
            date_df.to_sql(
                "dim_date",
                con=connection,
                if_exists="append",
                index=False
            )

            print("Dates loaded successfully!")
            print("Total date records:", len(date_df))
            print("First date:", date_df["full_date"].min())
            print("Last date:", date_df["full_date"].max())

except Exception as error:
    print("Date loading failed:", error)

finally:
    engine.dispose()
