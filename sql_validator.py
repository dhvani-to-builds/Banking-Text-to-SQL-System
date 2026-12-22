
from pathlib import Path
import duckdb
import sqlglot
from sqlglot import exp

# Locate the banking database
project_folder = Path(__file__).resolve().parent
database_path = project_folder / "database" / "banking.duckdb"

# Connect in read-only mode
connection = duckdb.connect(
    str(database_path),
    read_only=True
)

# Get permitted database tables
allowed_tables = {
    row[0].lower()
    for row in connection.execute("SHOW TABLES").fetchall()
}


def validate_sql(query):

    try:
        # Parse the SQL query
        statements = sqlglot.parse(
            query,
            read="duckdb"
        )

        # Only one SQL statement is permitted
        if len(statements) != 1 or statements[0] is None:
            return False, "Only one SQL statement is allowed."

        parsed = statements[0]

        # Only SELECT queries are permitted
        if not isinstance(parsed, exp.Select):
            return False, "Only SELECT queries are allowed."

        # Check table names
        tables = list(parsed.find_all(exp.Table))

        if not tables:
            return False, "Query must access an approved banking table."

        for table in tables:
            if table.name.lower() not in allowed_tables:
                return False, (
                    f"Access denied: table '{table.name}' is not approved."
                )

        return True, "SQL query passed security validation."

    except Exception as error:
        return False, f"Invalid SQL query: {error}"


if __name__ == "__main__":

    print("BANKING SQL SECURITY VALIDATOR")
    print("--------------------------------")

    query = input("\nEnter SQL query: ")

    valid, message = validate_sql(query)

    print("\nValidation result:", message)

    if valid:
        print("Status: SAFE TO PROCEED")
    else:
        print("Status: BLOCKED")

    connection.close()
