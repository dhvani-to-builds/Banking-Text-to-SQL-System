
import duckdb

from pathlib import Path
from text_to_sql import generate_sql
from interactive_clarification import ask_clarification

PROJECT_FOLDER = Path(__file__).resolve().parent
DATABASE_PATH = PROJECT_FOLDER / "database" / "banking.duckdb"

connection = duckdb.connect(
    str(DATABASE_PATH),
    read_only=True
)

print("BANKING DATE FILTER TEST")
print("========================")

question = "Show recent transactions"

for choice in ["1", "2", "3"]:

    clarification = ask_clarification(question, choice)

    updated_question = clarification["updated_question"]

    sql_query = generate_sql(updated_question)

    print("\nSelected period:", clarification["user_clarification"])
    print("Generated SQL:")
    print(sql_query)

    result = connection.execute(sql_query).fetchall()

    print("Number of matching transactions:", len(result))

connection.close()

print("\nDATE FILTER TEST COMPLETED")
