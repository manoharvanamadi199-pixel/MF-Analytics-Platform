
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# 2. LOAD DATASETS
# ==========================================

fund_file = next(RAW_DIR.glob("*fund_master*.csv"))
nav_file = next(RAW_DIR.glob("*nav_history*.csv"))

fund_df = pd.read_csv(fund_file)
nav_df = pd.read_csv(nav_file)

print("Fund Master Shape:", fund_df.shape)
print("NAV History Shape:", nav_df.shape)

# ==========================================
# 3. CLEAN AMFI CODES
# ==========================================

fund_df["amfi_code"] = (
    pd.to_numeric(fund_df["amfi_code"], errors="coerce")
    .astype("Int64")
)

nav_df["amfi_code"] = (
    pd.to_numeric(nav_df["amfi_code"], errors="coerce")
    .astype("Int64")
)

# ==========================================
# 4. VALIDATE AMFI CODES
# ==========================================

fund_codes = set(fund_df["amfi_code"].dropna())
nav_codes = set(nav_df["amfi_code"].dropna())

matched_codes = fund_codes.intersection(nav_codes)
missing_codes = fund_codes - nav_codes
extra_nav_codes = nav_codes - fund_codes

print("\n" + "=" * 65)
print("AMFI CODE VALIDATION")
print("=" * 65)

print("Unique Fund Master Codes:", len(fund_codes))
print("Unique NAV History Codes:", len(nav_codes))
print("Matched Codes:", len(matched_codes))
print("Missing Codes in NAV History:", len(missing_codes))
print("Extra Codes in NAV History:", len(extra_nav_codes))

if missing_codes:
    print("\nMissing AMFI Codes:")
    print(sorted(missing_codes))
else:
    print("\nAll Fund Master codes exist in NAV History.")

# ==========================================
# 5. FUND MASTER EXPLORATION
# ==========================================

print("\n" + "=" * 65)
print("FUND MASTER EXPLORATION")
print("=" * 65)

columns_to_explore = [
    "fund_house",
    "category",
    "sub_category",
    "risk_category"
]

for column in columns_to_explore:
    if column in fund_df.columns:
        print(f"\nUnique {column}:")
        print(sorted(fund_df[column].dropna().astype(str).unique()))

# ==========================================
# 6. NAV DATA QUALITY CHECKS
# ==========================================

nav_df["date"] = pd.to_datetime(
    nav_df["date"], errors="coerce"
)

nav_df["nav"] = pd.to_numeric(
    nav_df["nav"], errors="coerce"
)

duplicate_rows = nav_df.duplicated().sum()
missing_nav = nav_df["nav"].isna().sum()
invalid_nav = (nav_df["nav"] <= 0).sum()
missing_dates = nav_df["date"].isna().sum()

print("\n" + "=" * 65)
print("NAV DATA QUALITY")
print("=" * 65)

print("Duplicate Rows:", duplicate_rows)
print("Missing NAV Values:", missing_nav)
print("Non-positive NAV Values:", invalid_nav)
print("Invalid/Missing Dates:", missing_dates)

# ==========================================
# 7. GENERATE CODE VALIDATION REPORT
# ==========================================

code_report = fund_df[["amfi_code", "scheme_name", "fund_house"]].copy()

code_report["nav_history_match"] = (
    code_report["amfi_code"].isin(nav_codes)
)

report_path = PROCESSED_DIR / "amfi_code_validation.csv"

code_report.to_csv(report_path, index=False)

# ==========================================
# 8. GENERATE DATA QUALITY SUMMARY
# ==========================================

summary = f"""
MF ANALYTICS PLATFORM - DATA QUALITY SUMMARY

FUND MASTER
-----------
Total rows: {len(fund_df)}
Total columns: {len(fund_df.columns)}
Unique AMFI codes: {len(fund_codes)}

NAV HISTORY
-----------
Total rows: {len(nav_df)}
Total columns: {len(nav_df.columns)}
Unique AMFI codes: {len(nav_codes)}

AMFI CODE VALIDATION
--------------------
Matched codes: {len(matched_codes)}
Missing codes: {len(missing_codes)}
Extra NAV codes: {len(extra_nav_codes)}

NAV DATA QUALITY
----------------
Duplicate rows: {duplicate_rows}
Missing NAV values: {missing_nav}
Non-positive NAV values: {invalid_nav}
Invalid dates: {missing_dates}

VALIDATION STATUS
-----------------
{"PASS: All Fund Master codes exist in NAV History."
 if not missing_codes
 else "REVIEW: Some Fund Master codes are missing from NAV History."}
"""

summary_path = PROCESSED_DIR / "data_quality_summary.txt"

summary_path.write_text(summary, encoding="utf-8")

print("\n" + summary)
print("Code report saved:", report_path)
print("Quality summary saved:", summary_path)
