
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

fund_file = next(RAW_DIR.glob("*fund_master*.csv"))
fund_df = pd.read_csv(fund_file, dtype={"amfi_code": str})

fund_df["amfi_code"] = fund_df["amfi_code"].str.strip()

schemes = {
    "119018": "119018_HDFC_Large_Cap_Direct_nav.csv",
    "119598": "119598_SBI_Large_Cap_Direct_nav.csv",
    "120586": "120586_ICICI_Prudential_Large_Cap_Direct_nav.csv",
    "118632": "118632_Nippon_Large_Cap_Direct_nav.csv",
    "120465": "120465_Axis_Large_Cap_Direct_nav.csv",
    "120152": "120152_Kotak_Large_Cap_Direct_nav.csv"
}

results = []

for code, filename in schemes.items():

    api_file = RAW_DIR / filename

    master_match = fund_df[fund_df["amfi_code"] == code]

    if not api_file.exists():
        print("Missing API file:", filename)
        continue

    api_df = pd.read_csv(api_file)

    api_name = api_df["scheme_name"].iloc[0]

    if master_match.empty:
        master_name = "Not found in fund master"
        master_house = ""
        status = "NOT IN FUND MASTER"
    else:
        master_name = master_match["scheme_name"].iloc[0]
        master_house = master_match["fund_house"].iloc[0]
        status = "REVIEW NAME" if (
            master_name.lower() not in api_name.lower()
            and api_name.lower() not in master_name.lower()
        ) else "NAME SIMILAR"

    results.append({
        "amfi_code": code,
        "master_scheme_name": master_name,
        "master_fund_house": master_house,
        "api_scheme_name": api_name,
        "comparison_status": status
    })

report = pd.DataFrame(results)

print("\nAPI vs FUND MASTER COMPARISON")
print(report.to_string(index=False))

output_file = OUTPUT_DIR / "api_master_comparison.csv"
report.to_csv(output_file, index=False)

print("\nSaved:", output_file)
