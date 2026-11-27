
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

# Find original fund master and NAV history files
fund_files = list(RAW_DIR.glob("*fund_master*.csv"))
nav_files = list(RAW_DIR.glob("*nav_history*.csv"))

for label, files in [
    ("FUND MASTER", fund_files),
    ("NAV HISTORY", nav_files)
]:
    print("\n" + "=" * 65)
    print(label)
    print("=" * 65)

    if not files:
        print("File not found!")
        continue

    for file in files:
        df = pd.read_csv(file)

        print("\nFilename:", file.name)
        print("Shape:", df.shape)
        print("Columns:", df.columns.tolist())
        print("\nFirst 5 rows:")
        print(df.head())
