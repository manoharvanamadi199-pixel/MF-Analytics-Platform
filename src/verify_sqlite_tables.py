
import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parents[1] / "bluestock_mf.db"

connection = sqlite3.connect(db_path)

query = """
SELECT name
FROM sqlite_master
WHERE type = 'table'
AND name NOT LIKE 'sqlite_%'
ORDER BY name;
"""

tables = connection.execute(query).fetchall()

print("SQLite tables:")
for table in tables:
    print("-", table[0])

print("\nTotal tables:", len(tables))

if "fact_transactions" in [table[0] for table in tables]:
    print("Transaction table name is correct.")
else:
    print("WARNING: fact_transactions table is missing.")

connection.close()
