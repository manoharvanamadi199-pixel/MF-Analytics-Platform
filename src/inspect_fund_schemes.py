
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

fund_file = next(RAW_DIR.glob("*fund_master*.csv"))

df = pd.read_csv(fund_file)

print("\nALL 40 FUND MASTER SCHEMES")
print("=" * 90)

for _, row in df.iterrows():
    print(
        f"Code: {row['amfi_code']} | "
        f"Fund House: {row['fund_house']} | "
        f"Scheme: {row['scheme_name']} | "
        f"Plan: {row['plan']}"
    )

# Filter Direct Plan schemes
direct_df = df[
    df["scheme_name"].str.contains(
        "Direct", case=False, na=False
    )
]

print("\nDIRECT PLAN SCHEMES")
print("=" * 90)

print(
    direct_df[
        ["amfi_code", "fund_house", "scheme_name", "plan"]
    ].to_string(index=False)
)
