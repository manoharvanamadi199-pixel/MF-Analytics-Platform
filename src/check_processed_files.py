
from pathlib import Path

data_folder = Path("data/processed")

files = sorted(data_folder.glob("*_cleaned.csv"))

print("Cleaned CSV files found:", len(files))
print("-" * 45)

for file in files:
    print(file.name)

if len(files) == 10:
    print("\nAll 10 cleaned datasets are available!")
else:
    print("\nPlease check your processed folder.")
