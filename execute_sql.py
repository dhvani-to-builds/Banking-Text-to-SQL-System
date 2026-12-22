
from pathlib import Path
import duckdb

# Find the banking database
project_folder = Path(__file__).resolve().parent
database_path = project_folder / "database" / "banking.duckdb"

# Connect to the database
connection = duckdb.connect(
    str(database_path),
    read_only=True
)

def execute_query(sql_query):
    try:
        # Allow only SELECT queries
        if not sql_query.strip().lower().startswith("select"):
            print("Only SELECT queries are allowed.")
            return

        result = connection.execute(sql_query).fetchdf()

        print("\nQUERY RESULTS:")
        print(result.to_string(index=False))

    except Exception as error:
        print("Error:", error)


if __name__ == "__main__":
    print("BANKING DATABASE QUERY SYSTEM")
    print("-----------------------------")

    query = input("Enter SQL query: ")

    execute_query(query)

    connection.close()
