
import requests
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT DIRECTORIES
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. SCHEME CODES
# ==========================================

schemes = {
    "HDFC_Large_Cap_Direct": "119018",
    "SBI_Large_Cap_Direct": "119598",
    "ICICI_Prudential_Large_Cap_Direct": "120586",
    "Nippon_Large_Cap_Direct": "118632",
    "Axis_Large_Cap_Direct": "120465",
    "Kotak_Large_Cap_Direct": "120152"
}


# ==========================================
# 3. EXPECTED SCHEME NAME KEYWORDS
# ==========================================

expected_terms = {
    "HDFC_Large_Cap_Direct": ["hdfc", "large cap"],
    "SBI_Large_Cap_Direct": ["sbi", "large cap"],
    "ICICI_Prudential_Large_Cap_Direct": [
        "icici prudential", "large cap"
    ],
    "Nippon_Large_Cap_Direct": [
        "nippon india", "large cap"
    ],
    "Axis_Large_Cap_Direct": ["axis", "large cap"],
    "Kotak_Large_Cap_Direct": ["kotak", "large cap"]
}


# ==========================================
# 4. FETCH AND VALIDATE NAV DATA
# ==========================================

validation_results = []

for expected_name, scheme_code in schemes.items():

    url = f"https://api.mfapi.in/mf/{scheme_code}"

    try:
        print(f"\nFetching {expected_name} ({scheme_code})...")

        response = requests.get(url, timeout=30)
        response.raise_for_status()

        payload = response.json()

        metadata = payload.get("meta", {})
        nav_data = payload.get("data", [])

        if not nav_data:
            print("No NAV records returned.")
            continue

        actual_name = metadata.get("scheme_name", "")
        actual_code = str(metadata.get("scheme_code", ""))

        # Validate returned scheme code
        code_match = actual_code == scheme_code

        # Validate scheme name
        actual_name_lower = actual_name.lower()

        name_match = all(
            term in actual_name_lower
            for term in expected_terms[expected_name]
        )

        status = (
            "MATCH"
            if code_match and name_match
            else "MISMATCH"
        )

        # Convert API response to DataFrame
        df = pd.DataFrame(nav_data)

        df["date"] = pd.to_datetime(
            df["date"],
            format="%d-%m-%Y",
            errors="coerce"
        )

        df["nav"] = pd.to_numeric(
            df["nav"],
            errors="coerce"
        )

        df["scheme_code"] = actual_code
        df["scheme_name"] = actual_name
        df["fund_house"] = metadata.get("fund_house", "")
        df["expected_name"] = expected_name
        df["validation_status"] = status

        # Save NAV data
        output_file = RAW_DIR / f"{scheme_code}_{expected_name}_nav.csv"

        df.to_csv(output_file, index=False)

        print("Expected:", expected_name)
        print("Actual:", actual_name)
        print("Code match:", code_match)
        print("Name match:", name_match)
        print("Validation:", status)
        print("Records fetched:", len(df))
        print("Saved:", output_file)

        validation_results.append({
            "expected_name": expected_name,
            "scheme_code": scheme_code,
            "actual_scheme_code": actual_code,
            "actual_name": actual_name,
            "fund_house": metadata.get("fund_house", ""),
            "records": len(df),
            "validation_status": status
        })

    except requests.RequestException as error:
        print(f"Request failed for {scheme_code}: {error}")

    except (ValueError, KeyError) as error:
        print(f"Could not process {scheme_code}: {error}")


# ==========================================
# 5. SAVE VALIDATION REPORT
# ==========================================

if validation_results:

    report_df = pd.DataFrame(validation_results)

    report_file = PROCESSED_DIR / "scheme_validation_report.csv"

    report_df.to_csv(report_file, index=False)

    print("\n" + "=" * 70)
    print("SCHEME VALIDATION SUMMARY")
    print("=" * 70)

    print(report_df.to_string(index=False))

    print("\nReport saved to:", report_file)

print("\nNAV fetching process completed.")
