
from pathlib import Path
import duckdb
import sqlglot
from sqlglot import exp
from difflib import get_close_matches

# Locate the banking database
project_folder = Path(__file__).resolve().parent
database_path = project_folder / "database" / "banking.duckdb"

connection = duckdb.connect(
    str(database_path),
    read_only=True
)

# Get the actual table names
tables = [
    row[0]
    for row in connection.execute("SHOW TABLES").fetchall()
]


def detect_and_correct_sql(sql_query):

    print("\nChecking SQL query...")

    try:
        parsed = sqlglot.parse_one(
            sql_query,
            read="duckdb"
        )

    except Exception as error:
        return (
            "SQL syntax error detected.",
            f"Please check your SQL syntax. Details: {error}"
        )

    # Check whether the referenced tables exist
    for table in parsed.find_all(exp.Table):

        table_name = table.name

        if table_name.lower() not in [
            name.lower() for name in tables
        ]:

            suggestion = get_close_matches(
                table_name,
                tables,
                n=1,
                cutoff=0.6
            )

            if suggestion:
                corrected_name = suggestion[0]

                corrected_sql = parsed.sql(
                    dialect="duckdb"
                )

                corrected_sql = corrected_sql.replace(
                    table_name,
                    corrected_name
                )

                return (
                    "Table name error detected.",
                    f"Suggested correction: {corrected_sql}"
                )

            return (
                "Unknown table detected.",
                f"Table '{table_name}' does not exist."
            )

    return (
        "No table-name errors detected.",
        "Your SQL query passed the basic checks."
    )


if __name__ == "__main__":

    print("SEMANTIC SQL ERROR DETECTION SYSTEM")
    print("----------------------------------")

    query = input("\nEnter SQL query: ")

    message, result = detect_and_correct_sql(query)

    print("\nDetection result:", message)
    print(result)

    connection.close()

