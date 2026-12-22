
from pathlib import Path
import duckdb

# Find the project folder
project_folder = Path(__file__).resolve().parent

# Find the banking dataset folder
data_folder = project_folder / "data" / "raw" / "banking_dataset"

# Create database folder if needed
database_folder = project_folder / "database"
database_folder.mkdir(exist_ok=True)

# Database file location
database_path = database_folder / "banking.duckdb"

# Banking dataset table names
table_names = [
    "branches",
    "merchants",
    "customers",
    "accounts",
    "transactions"
]

print("\nBANKING DATABASE LOADING STARTED")
print("--------------------------------")

# Check that all five files exist
missing = [
    name for name in table_names
    if not (data_folder / f"{name}.parquet").exists()
]

if missing:
    print("Missing files:", missing)
    raise SystemExit("Please check your dataset folder.")

# Connect to DuckDB
connection = duckdb.connect(str(database_path))

# Load each dataset
for table in table_names:
    file_path = data_folder / f"{table}.parquet"

    connection.execute(
        f"CREATE OR REPLACE TABLE {table} AS "
        "SELECT * FROM read_parquet(?)",
        [str(file_path)]
    )

    count = connection.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(f"{table}: {count} records loaded")

connection.close()

print("--------------------------------")
print("DATABASE LOADING FINISHED!")
print("Database location:", database_path)
