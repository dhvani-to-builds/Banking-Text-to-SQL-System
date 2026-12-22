
from pathlib import Path
import duckdb
from text_to_sql import generate_sql
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from ambiguity_detection import detect_ambiguity
from interactive_clarification import ask_clarification
from sql_validator import validate_sql
from semantic_sql_correction import detect_and_correct_sql


# Find the banking database
PROJECT_FOLDER = Path(__file__).resolve().parent
DATABASE_PATH = PROJECT_FOLDER / "database" / "banking.duckdb"


# Create FastAPI application
app = FastAPI(
    title="Intelligent Banking Text-to-SQL System",
    description="Convert banking questions into SQL queries",
    version="1.0"
)


# Input format for banking questions
class BankingQuestion(BaseModel):
    question: str
    clarification_choice: str = None


@app.get("/")
def home():
    return {
        "message": "Welcome to Banking Text-to-SQL System",
        "status": "Backend is running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post("/ask")
def ask_banking_question(request: BankingQuestion):

    question = request.question.strip()

    if not question:
        return {"error": "Please enter a banking question."}

    ambiguity = detect_ambiguity(question)

    if ambiguity.get("is_ambiguous", False):

        clarification = ask_clarification(
            question,
            request.clarification_choice
        )

        if clarification.get("needs_clarification"):
            return {
                "status": "clarification_required",
                "message": clarification["clarification_question"],
                "options": clarification["options"]
            }

        if clarification.get("error"):
            return {"message": clarification["error"]}

        question = clarification["updated_question"]

    sql_query = generate_sql(question)

    if sql_query is None:
        return {
            "message": "Sorry! I could not understand your question."
        }
    error_type, correction_result = detect_and_correct_sql(sql_query)

    if error_type != "No table-name errors detected.":
        return {
        "message": "Semantic SQL error detected.",
        "error_type": error_type,
        "suggestion": correction_result
    }

    valid, message = validate_sql(sql_query)

    if not valid:
        return {
            "message": "SQL validation failed.",
            "details": message
        }

    try:
        connection = duckdb.connect(
            str(DATABASE_PATH),
            read_only=True
        )

        limited_query = (
            f"SELECT * FROM ({sql_query.rstrip().rstrip(';')}) "
            "AS banking_results LIMIT 20"
        )

        cursor = connection.execute(limited_query)

        columns = [item[0] for item in cursor.description]
        rows = cursor.fetchall()

        records = [
            dict(zip(columns, row))
            for row in rows
        ]

        connection.close()

        return {
            "question": question,
            "generated_sql": sql_query,
            "validation": message,
            "total_records_displayed": len(records),
            "results": records
        }

    except Exception as error:
        return {
            "message": "Database execution error.",
            "details": str(error)
        }

 
@app.get("/interface")
def open_interface():
    frontend_path = PROJECT_FOLDER / "frontend.html"

    if not frontend_path.exists():
        return {"error": "frontend.html file not found"}

    return FileResponse(frontend_path)
