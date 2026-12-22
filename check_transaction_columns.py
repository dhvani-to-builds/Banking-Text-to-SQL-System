
from pathlib import Path
import duckdb

PROJECT_FOLDER = Path(__file__).resolve().parent
DATABASE_PATH = PROJECT_FOLDER / "database" / "banking.duckdb"

connection = duckdb.connect(
    str(DATABASE_PATH),
    read_only=True
)

print("\nBANKING TRANSACTION DATE REPORT")
print("--------------------------------")

result = connection.execute("""
    SELECT
        COUNT(*) AS total_transactions,
        MIN(posted_at) AS earliest_transaction,
        MAX(posted_at) AS latest_transaction
    FROM transactions
""").fetchone()

print("Total transactions:", result[0])
print("Earliest transaction:", result[1])
print("Latest transaction:", result[2])

connection.close()
