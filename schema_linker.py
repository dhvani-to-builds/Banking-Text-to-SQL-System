
from pathlib import Path
from collections import deque
import json
import re


# --------------------------------------------------
# 1. LOAD SEMANTIC CATALOG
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

    with open(catalog_path, "r", encoding="utf-8") as file:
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
# 3. CONCEPT DETECTION
# --------------------------------------------------

def identify_relevant_concepts(question, catalog=None):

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
            "amount", "amounts", "value",
            "high-value", "low-value",
            "spending", "highest", "lowest",
            "largest", "smallest"
        ],

        "transaction_date": [
            "date", "recent", "latest",
            "today", "yesterday",
            "month", "year"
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
        ],

        "transaction_channel": [
            "channel", "channels",
            "payment channel", "payment channels"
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

    # Infer amount when a transaction has a numeric comparison.
    comparison_patterns = [
        r"\babove\b",
        r"\bover\b",
        r"\bgreater than\b",
        r"\bmore than\b",
        r"\bbelow\b",
        r"\bunder\b",
        r"\bless than\b",
        r"\bat least\b",
        r"\bat most\b"
    ]

    has_comparison = any(
        re.search(pattern, question)
        for pattern in comparison_patterns
    )

    has_number = bool(
        re.search(r"\d+(?:[,.]\d+)*", question)
    )

    has_transaction_context = bool(
        re.search(
            r"\b(transaction|transactions|payment|payments)\b",
            question
        )
    )

    if (
        has_transaction_context
        and has_number
        and has_comparison
        and "transaction_amount" not in matched_concepts
    ):

        matched_concepts.append("transaction_amount")

    return matched_concepts


# --------------------------------------------------
# 4. IDENTIFY PRIMARY ENTITY COLUMNS
# --------------------------------------------------

def is_primary_entity_column(
    table_name,
    column_name,
    concept
):

    # Main identifier columns for their own entities.
    primary_identifiers = {

        "customer_identifier": "customers.customer_id",

        "account_identifier": "accounts.account_id",

        "transaction_identifier": "transactions.transaction_id",

        "merchant_identifier": "merchants.merchant_id",

        "branch_identifier": "branches.branch_id"

    }

    expected_column = primary_identifiers.get(concept)

    if expected_column is not None:

        actual_column = f"{table_name}.{column_name}"

        return actual_column == expected_column

    # Non-identifier concepts are not foreign-key identifiers.
    return concept not in primary_identifiers


# --------------------------------------------------
# 5. MAP CONCEPTS TO DATABASE COLUMNS
# --------------------------------------------------

def map_concepts_to_columns(concepts, catalog):

    column_matches = []

    for table_name, table_info in catalog["tables"].items():

        for column_name, column_info in table_info["columns"].items():

            banking_concept = column_info.get(
                "banking_concept"
            )

            if banking_concept not in concepts:
                continue

            confidence = column_info.get(
                "confidence_score"
            )

            total_values = column_info.get(
                "non_null_values", 0
            )

            distinct_values = column_info.get(
                "distinct_values", 0
            )

            if total_values > 0:
                uniqueness_ratio = distinct_values / total_values
            else:
                uniqueness_ratio = 0

            confidence = (
                confidence if confidence is not None else 0
            )

            relevance_score = (
                0.7 * confidence
                + 0.3 * uniqueness_ratio
            )

            primary_column = is_primary_entity_column(
                table_name,
                column_name,
                banking_concept
            )

            column_matches.append({

                "table": table_name,

                "column": column_name,

                "concept": banking_concept,

                "data_type": column_info["data_type"],

                "confidence_score": confidence,

                "uniqueness_ratio": round(
                    uniqueness_ratio, 4
                ),

                "relevance_score": round(
                    relevance_score, 4
                ),

                "primary_entity_column": primary_column

            })

    column_matches.sort(
        key=lambda item: item["relevance_score"],
        reverse=True
    )

    return column_matches


# --------------------------------------------------
# 6. IDENTIFY RELEVANT TABLES
# --------------------------------------------------

def identify_relevant_tables(column_matches):

    relevant_tables = []

    for match in column_matches:

        # Do not treat foreign-key references as separate
        # primary entities.
        if not match["primary_entity_column"]:
            continue

        table_name = match["table"]

        if table_name not in relevant_tables:
            relevant_tables.append(table_name)

    return relevant_tables


# --------------------------------------------------
# 7. BUILD RELATIONSHIP GRAPH
# --------------------------------------------------

def build_relationship_graph(catalog):

    graph = {
        table_name: []
        for table_name in catalog["tables"]
    }

    for relationship in catalog["relationships"]:

        source = relationship["source_table"]
        target = relationship["target_table"]

        match_percentage = relationship.get(
            "match_percentage", 0
        )

        if match_percentage < 90:
            continue

        graph[source].append({

            "table": target,

            "relationship": relationship

        })

        graph[target].append({

            "table": source,

            "relationship": relationship

        })

    return graph


# --------------------------------------------------
# 8. FIND SHORTEST RELATIONSHIP PATH
# --------------------------------------------------

def find_shortest_relationship_path(
    start_table,
    target_table,
    graph
):

    if start_table not in graph or target_table not in graph:
        return None

    queue = deque([
        (start_table, [])
    ])

    visited = {start_table}

    while queue:

        current_table, path = queue.popleft()

        if current_table == target_table:
            return path

        for neighbor in graph[current_table]:

            next_table = neighbor["table"]

            if next_table not in visited:

                visited.add(next_table)

                new_path = path + [
                    neighbor["relationship"]
                ]

                queue.append((
                    next_table,
                    new_path
                ))

    return None


# --------------------------------------------------
# 9. SELECT RELEVANT RELATIONSHIPS
# --------------------------------------------------

def select_relevant_relationships(
    relevant_tables,
    catalog
):

    if len(relevant_tables) < 2:
        return []

    graph = build_relationship_graph(catalog)

    selected_relationships = []
    connected_tables = {relevant_tables[0]}

    for target_table in relevant_tables[1:]:

        if target_table in connected_tables:
            continue

        best_path = None

        for connected_table in connected_tables:

            path = find_shortest_relationship_path(
                connected_table,
                target_table,
                graph
            )

            if path is not None:

                if (
                    best_path is None
                    or len(path) < len(best_path)
                ):
                    best_path = path

        if best_path is None:
            continue

        for relationship in best_path:

            relationship_key = (
                relationship["source_table"],
                relationship["source_column"],
                relationship["target_table"],
                relationship["target_column"]
            )

            existing_keys = [
                (
                    item["source_table"],
                    item["source_column"],
                    item["target_table"],
                    item["target_column"]
                )
                for item in selected_relationships
            ]

            if relationship_key not in existing_keys:
                selected_relationships.append(relationship)

            connected_tables.add(
                relationship["source_table"]
            )

            connected_tables.add(
                relationship["target_table"]
            )

    return selected_relationships


# --------------------------------------------------
# 10. COMPLETE SCHEMA LINKING
# --------------------------------------------------

def link_question_to_schema(question, catalog):

    concepts = identify_relevant_concepts(
        question,
        catalog
    )

    column_matches = map_concepts_to_columns(
        concepts,
        catalog
    )

    relevant_tables = identify_relevant_tables(
        column_matches
    )

    relevant_relationships = select_relevant_relationships(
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
# 11. DISPLAY RESULTS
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

    print("\nRanked Database Column Candidates:")

    for match in result["column_matches"]:

        print(
            f"- {match['table']}.{match['column']}"
            f" | Concept: {match['concept']}"
            f" | Confidence: {match['confidence_score']}"
            f" | Uniqueness: {match['uniqueness_ratio']}"
            f" | Relevance: {match['relevance_score']}"
            f" | Primary Entity: {match['primary_entity_column']}"
        )

    print("\nSelected Relationship Paths:")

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
# 12. MAIN EXECUTION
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
