
from pathlib import Path
import duckdb

project_folder = Path(__file__).resolve().parent
database_path = project_folder / "database" / "banking.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

tables = ["customers", "accounts", "transactions", "merchants", "branches"]

for table in tables:
    print("\n" + "=" * 50)
    print("TABLE:", table.upper())
    print("=" * 50)

    print("\nCOLUMN DETAILS:")
    print(connection.execute(f"DESCRIBE {table}").fetchdf())

    print("\nFIRST 3 RECORDS:")
    print(connection.execute(f"SELECT * FROM {table} LIMIT 3").fetchdf())

connection.close()
