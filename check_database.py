
from pathlib import Path
import duckdb

project_folder = Path(__file__).resolve().parent
database_path = project_folder / "database" / "banking.duckdb"

connection = duckdb.connect(str(database_path))

print("\nBANKING DATABASE CHECK")
print("======================")

tables = connection.execute("SHOW TABLES").fetchall()

for (table_name,) in tables:
    print("\nTable:", table_name)

    count = connection.execute(
        f"SELECT COUNT(*) FROM {table_name}"
    ).fetchone()[0]

    print("Total records:", count)

connection.close()

print("\nDATABASE CHECK COMPLETED!")

