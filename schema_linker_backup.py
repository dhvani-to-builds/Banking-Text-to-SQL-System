
from pathlib import Path
import json
import re


# --------------------------------------------------
# 1. LOAD SEMANTIC SCHEMA CATALOG
# --------------------------------------------------

def load_semantic_catalog(catalog_path=None):

    project_folder = Path(__file__).resolve().parent

    if catalog_path is None:
        catalog_path = (
            project_folder
            / "database"
            / "semantic_catalog.json"
        )

    catalog_path = Path(catalog_path)

    if not catalog_path.exists():
        raise FileNotFoundError(
            f"Semantic catalog not found: {catalog_path}"
        )

    with open(
        catalog_path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# --------------------------------------------------
# 2. DISPLAY CATALOG SUMMARY
# --------------------------------------------------

def display_catalog_summary(catalog):

    print("\nSEMANTIC CATALOG LOADED")
    print("-----------------------")

    print(f"Database: {catalog['database']}")
    print(f"Tables: {len(catalog['tables'])}")

    total_columns = sum(
        len(table["columns"])
        for table in catalog["tables"].values()
    )

    print(f"Columns: {total_columns}")
    print(f"Relationships: {len(catalog['relationships'])}")


# --------------------------------------------------
# 3. IDENTIFY BANKING CONCEPTS
# --------------------------------------------------

def identify_relevant_concepts(question, catalog):

    question = question.lower()

    concept_keywords = {

        "customer_identifier": [
            "customer", "customers", "client", "clients"
        ],

        "account_identifier": [
            "account", "accounts"
        ],

        "transaction_identifier": [
            "transaction", "transactions",
            "payment", "payments"
        ],

        "transaction_amount": [
            "amount", "value", "high-value",
            "low-value", "spending"
        ],

        "transaction_date": [
            "date", "recent", "latest",
            "today", "yesterday", "month", "year"
        ],

        "merchant_identifier": [
            "merchant", "merchants", "store", "stores"
        ],

        "branch_identifier": [
            "branch", "branches"
        ],

        "customer_name": [
            "name", "names"
        ],

        "customer_risk_level": [
            "risk", "risky", "risk level"
        ]
    }

    matched_concepts = []

    for concept, keywords in concept_keywords.items():

        for keyword in keywords:

            pattern = (
                r"(?<!\w)"
                + re.escape(keyword)
                + r"(?!\w)"
            )

            if re.search(pattern, question):

                matched_concepts.append(concept)
                break

    return matched_concepts


# --------------------------------------------------
# 4. MAP CONCEPTS TO ACTUAL DATABASE COLUMNS
# --------------------------------------------------

def map_concepts_to_columns(concepts, catalog):

    column_matches = []

    for table_name, table_info in catalog["tables"].items():

        for column_name, column_info in table_info["columns"].items():

            banking_concept = column_info.get(
                "banking_concept"
            )

            if banking_concept in concepts:

                column_matches.append({

                    "table": table_name,

                    "column": column_name,

                    "concept": banking_concept,

                    "data_type": column_info["data_type"],

                    "confidence_score": column_info.get(
                        "confidence_score"
                    )

                })

    return column_matches


# --------------------------------------------------
# 5. IDENTIFY RELEVANT TABLES
# --------------------------------------------------

def identify_relevant_tables(column_matches):

    relevant_tables = []

    for match in column_matches:

        table_name = match["table"]

        if table_name not in relevant_tables:

            relevant_tables.append(table_name)

    return relevant_tables


# --------------------------------------------------
# 6. IDENTIFY RELEVANT RELATIONSHIPS
# --------------------------------------------------

def identify_relevant_relationships(
    relevant_tables,
    catalog
):

    relevant_relationships = []

    for relationship in catalog["relationships"]:

        source_table = relationship["source_table"]

        target_table = relationship["target_table"]

        if (
            source_table in relevant_tables
            or target_table in relevant_tables
        ):

            relevant_relationships.append(relationship)

    return relevant_relationships


# --------------------------------------------------
# 7. COMPLETE SCHEMA LINKING
# --------------------------------------------------

def link_question_to_schema(question, catalog):

    # Identify concepts in the question
    concepts = identify_relevant_concepts(
        question,
        catalog
    )

    # Map concepts to actual database columns
    column_matches = map_concepts_to_columns(
        concepts,
        catalog
    )

    # Identify relevant tables
    relevant_tables = identify_relevant_tables(
        column_matches
    )

    # Identify relevant relationships
    relevant_relationships = identify_relevant_relationships(
        relevant_tables,
        catalog
    )

    return {

        "question": question,

        "matched_concepts": concepts,

        "relevant_tables": relevant_tables,

        "column_matches": column_matches,

        "relevant_relationships": relevant_relationships

    }


# --------------------------------------------------
# 8. DISPLAY SCHEMA LINKING RESULTS
# --------------------------------------------------

def display_schema_linking_results(result):

    print("\nSCHEMA LINKING RESULTS")
    print("----------------------")

    print("\nQuestion:")
    print(result["question"])

    print("\nMatched Banking Concepts:")

    for concept in result["matched_concepts"]:
        print(f"- {concept}")

    print("\nRelevant Tables:")

    for table in result["relevant_tables"]:
        print(f"- {table}")

    print("\nMatched Database Columns:")

    for match in result["column_matches"]:

        print(
            f"- {match['table']}.{match['column']}"
            f" | Concept: {match['concept']}"
            f" | Confidence: {match['confidence_score']}"
        )

    print("\nRelevant Relationships:")

    for relationship in result["relevant_relationships"]:

        print(
            f"- {relationship['source_table']}."
            f"{relationship['source_column']}"
            f" --> "
            f"{relationship['target_table']}."
            f"{relationship['target_column']}"
            f" | Match: {relationship['match_percentage']}%"
        )


# --------------------------------------------------
# 9. MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    catalog = load_semantic_catalog()

    display_catalog_summary(catalog)

    test_question = (
        "Find customers who made high-value transactions"
    )

    result = link_question_to_schema(
        test_question,
        catalog
    )

    display_schema_linking_results(result)
