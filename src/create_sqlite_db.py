
import sqlite3
from pathlib import Path

# Project paths
PROJECT_DIR = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_DIR / "bluestock_mf.db"
SCHEMA_PATH = PROJECT_DIR / "sql" / "schema_sqlite.sql"

# Check schema file
if not SCHEMA_PATH.exists():
    raise FileNotFoundError(f"Schema file not found: {SCHEMA_PATH}")

# Prevent accidental replacement of an existing database
if DB_PATH.exists():
    raise FileExistsError(
        f"Database already exists: {DB_PATH}. "
        "Stopping to protect existing data."
    )

# Create SQLite database
connection = sqlite3.connect(DB_PATH)

try:
    connection.execute("PRAGMA foreign_keys = ON")

    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    connection.executescript(schema_sql)

    # Verify tables
    tables = connection.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
        ORDER BY name
    """).fetchall()

    print("SQLite database created successfully!")
    print(f"Database: {DB_PATH}")
    print(f"Number of tables: {len(tables)}")

    print("\nCreated tables:")
    for table in tables:
        print("-", table[0])

    if len(tables) != 12:
        raise RuntimeError(
            f"Expected 12 tables, but found {len(tables)}"
        )

finally:
    connection.close()
