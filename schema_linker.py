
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
            "customer", "customers", "client", "clients",
            "account holder", "account holders",
            "bank customer", "bank customers"
        ],

        "account_identifier": [
            "account", "accounts", "bank account",
            "bank accounts", "banking account",
            "banking accounts"
        ],

        "transaction_identifier": [
            "transaction", "transactions", "payment",
            "payments", "transfer", "transfers",
            "withdrawal", "withdrawals", "deposit",
            "deposits", "purchase", "purchases",
            "financial movement", "financial movements",
            "financial activity", "financial activities",
            "payment record", "payment records",
            "transaction record", "transaction records"
        ],

        "transaction_amount": [
            "amount", "amounts", "transaction amount",
            "transaction amounts", "payment amount",
            "payment amounts", "transfer amount",
            "transfer amounts", "monetary value",
            "monetary values", "transaction value",
            "transaction values", "high-value", "low-value",
            "highest-value", "lowest-value", "spending",
            "expenditure"
        ],

        "transaction_date": [
            "date", "dates", "recent", "latest", "newest",
            "today", "yesterday", "this week", "last week",
            "this month", "last month", "this year", "last year"
        ],

        "merchant_identifier": [
            "merchant", "merchants", "store", "stores",
            "business", "businesses", "vendor", "vendors",
            "payee", "payees", "beneficiary", "beneficiaries",
            "recipient", "recipients", "seller", "sellers"
        ],

        "branch_identifier": [
            "branch", "branches", "bank branch", "bank branches"
        ],

        "customer_first_name": [
            "first name", "first names",
            "given name", "given names"
        ],

        "customer_last_name": [
            "last name", "last names", "surname", "surnames",
            "family name", "family names"
        ],

        "customer_risk_level": [
            "risk", "risky", "risk level", "risk levels",
            "high risk", "low risk", "risk category",
            "risk categories"
        ],

        "transaction_channel": [
            "channel", "channels", "payment channel",
            "payment channels", "transaction channel",
            "transaction channels", "transaction method",
            "transaction methods", "payment method",
            "payment methods", "mobile banking",
            "online banking", "internet banking",
            "branch banking", "mobile app", "mobile application"
        ],

        "transaction_type": [
            "transaction type", "transaction types",
            "payment type", "payment types", "transfer type",
            "transfer types", "cash withdrawal",
            "cash withdrawals", "withdrawal type",
            "withdrawal types", "deposit type", "deposit types",
            "purchase type", "purchase types", "transfer",
            "transfers", "withdrawal", "withdrawals",
            "deposit", "deposits", "purchase", "purchases"
        ],

        "transaction_direction": [
            "transaction direction", "payment direction",
            "incoming", "outgoing", "inbound", "outbound",
            "money received", "money sent", "funds received",
            "funds sent", "debit", "debits", "credit", "credits"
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

                if concept not in matched_concepts:
                    matched_concepts.append(concept)

                break

    # Transaction context

    transaction_context = bool(
        re.search(
            r"\b("
            r"transaction|transactions|payment|payments|"
            r"transfer|transfers|withdrawal|withdrawals|"
            r"deposit|deposits|purchase|purchases|"
            r"financial movement|financial movements|"
            r"financial activity|financial activities"
            r")\b",
            question
        )
    )

    # Amount-related intent

    amount_context = bool(
        re.search(
            r"\b("
            r"amount|amounts|value|values|monetary|"
            r"spending|expenditure|high-value|low-value|"
            r"highest-value|lowest-value"
            r")\b",
            question
        )
    )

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

    numeric_amount_intent = (
        transaction_context
        and has_number
        and has_comparison
    )

    size_keywords = bool(
        re.search(
            r"\b("
            r"large|larger|largest|small|smaller|smallest|"
            r"high|higher|highest|low|lower|lowest"
            r")\b",
            question
        )
    )

    financial_size_intent = (
        size_keywords
        and transaction_context
        and (
            amount_context
            or bool(
                re.search(
                    r"\b(monetary|financial|spending|expenditure)\b",
                    question
                )
            )
        )
    )

    if (
        amount_context
        or numeric_amount_intent
        or financial_size_intent
    ):

        if "transaction_amount" not in matched_concepts:
            matched_concepts.append("transaction_amount")

    # Transaction type inference

    transaction_type_context = bool(
        re.search(
            r"\b("
            r"transfer|transfers|withdrawal|withdrawals|"
            r"deposit|deposits|purchase|purchases|"
            r"cash withdrawal|cash withdrawals"
            r")\b",
            question
        )
    )

    if (
        transaction_type_context
        and "transaction_type" not in matched_concepts
    ):
        matched_concepts.append("transaction_type")

    # Channel inference

    channel_context = bool(
        re.search(
            r"\b("
            r"mobile banking|online banking|internet banking|"
            r"branch banking|mobile app|mobile application|"
            r"atm|transaction method|transaction methods|"
            r"payment method|payment methods"
            r")\b",
            question
        )
    )

    if (
        channel_context
        and "transaction_channel" not in matched_concepts
    ):
        matched_concepts.append("transaction_channel")

    # Direction inference

    direction_context = bool(
        re.search(
            r"\b("
            r"incoming|outgoing|inbound|outbound|"
            r"money received|money sent|funds received|"
            r"funds sent|debit|debits|credit|credits"
            r")\b",
            question
        )
    )

    if (
        direction_context
        and "transaction_direction" not in matched_concepts
    ):
        matched_concepts.append("transaction_direction")

    return matched_concepts


# --------------------------------------------------
# 4. INFER ENTITY IDENTIFIER COLUMNS
# --------------------------------------------------

def infer_primary_entity_columns(catalog):
    """
    Infer the most likely entity-defining column for each
    banking identifier concept.

    Uses:
    1. Semantic concept.
    2. Column uniqueness ratio.
    3. Non-null ratio.
    4. Semantic confidence.
    5. Relationship endpoint evidence.

    This is heuristic inference, not formal PK discovery.
    """

    identifier_concepts = {
        "customer_identifier",
        "account_identifier",
        "transaction_identifier",
        "merchant_identifier",
        "branch_identifier"
    }

    candidates = {
        concept: []
        for concept in identifier_concepts
    }

    # Collect relationship endpoint evidence.

    relationship_endpoints = set()

    for relationship in catalog.get("relationships", []):

        relationship_endpoints.add((
            relationship.get("source_table"),
            relationship.get("source_column")
        ))

        relationship_endpoints.add((
            relationship.get("target_table"),
            relationship.get("target_column")
        ))

    # Examine all columns dynamically.

    for table_name, table_info in catalog["tables"].items():

        for column_name, column_info in table_info["columns"].items():

            concept = column_info.get("banking_concept")

            if concept not in identifier_concepts:
                continue

            total_rows = column_info.get("total_rows", 0)
            non_null_values = column_info.get(
                "non_null_values", 0
            )
            distinct_values = column_info.get(
                "distinct_values", 0
            )

            if total_rows <= 0 or non_null_values <= 0:
                continue

            uniqueness_ratio = (
                distinct_values / non_null_values
            )

            non_null_ratio = (
                non_null_values / total_rows
            )

            confidence = column_info.get(
                "confidence_score"
            )

            if confidence is None:
                confidence = 0

            # Reject columns that are unlikely to represent
            # a unique entity identifier.

            if uniqueness_ratio < 0.80:
                continue

            if non_null_ratio < 0.80:
                continue

            relationship_evidence = (
                (table_name, column_name)
                in relationship_endpoints
            )

            # Score the candidate using catalog evidence.

            score = (
                0.65 * uniqueness_ratio
                + 0.15 * non_null_ratio
                + 0.20 * confidence
            )

            if relationship_evidence:
                score += 0.02

            candidates[concept].append({

                "table": table_name,

                "column": column_name,

                "score": score,

                "uniqueness_ratio": uniqueness_ratio,

                "non_null_ratio": non_null_ratio,

                "confidence_score": confidence,

                "relationship_evidence": relationship_evidence

            })

    # Select the highest-scoring candidate for each concept.

    inferred_identifiers = {}

    for concept, concept_candidates in candidates.items():

        if not concept_candidates:
            continue

        concept_candidates.sort(
            key=lambda item: (
                item["score"],
                item["uniqueness_ratio"],
                item["non_null_ratio"]
            ),
            reverse=True
        )

        best_candidate = concept_candidates[0]

        inferred_identifiers[concept] = (
            best_candidate["table"],
            best_candidate["column"]
        )

    return inferred_identifiers


# --------------------------------------------------
# 5. IDENTIFY PRIMARY ENTITY COLUMNS
# --------------------------------------------------

def is_primary_entity_column(
    table_name,
    column_name,
    concept,
    inferred_identifiers=None
):
    """
    Check whether a column is the inferred main identifier
    for its semantic entity.

    Non-identifier concepts remain eligible as normal columns.
    """

    identifier_concepts = {
        "customer_identifier",
        "account_identifier",
        "transaction_identifier",
        "merchant_identifier",
        "branch_identifier"
    }

    if concept not in identifier_concepts:
        return True

    if inferred_identifiers is None:
        return False

    expected_column = inferred_identifiers.get(concept)

    if expected_column is None:
        return False

    return expected_column == (table_name, column_name)


# --------------------------------------------------
# 6. MAP CONCEPTS TO DATABASE COLUMNS
# --------------------------------------------------

def map_concepts_to_columns(concepts, catalog):

    column_matches = []

    # Infer entity identifiers once for the catalog.

    inferred_identifiers = infer_primary_entity_columns(
        catalog
    )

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
                uniqueness_ratio = (
                    distinct_values / total_values
                )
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
                banking_concept,
                inferred_identifiers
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
# 7. IDENTIFY RELEVANT TABLES
# --------------------------------------------------

def identify_relevant_tables(column_matches):

    relevant_tables = []

    for match in column_matches:

        if not match["primary_entity_column"]:
            continue

        table_name = match["table"]

        if table_name not in relevant_tables:
            relevant_tables.append(table_name)

    return relevant_tables


# --------------------------------------------------
# 8. BUILD RELATIONSHIP GRAPH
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
# 9. FIND SHORTEST RELATIONSHIP PATH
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
# 10. SELECT RELEVANT RELATIONSHIPS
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
# 11. COMPLETE SCHEMA LINKING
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
# 12. DISPLAY RESULTS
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
# 13. MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    catalog = load_semantic_catalog()

    display_catalog_summary(catalog)

    print("\nINFERRED ENTITY IDENTIFIERS")
    print("---------------------------")

    inferred_identifiers = infer_primary_entity_columns(
        catalog
    )

    for concept, identifier in inferred_identifiers.items():

        print(
            f"{concept}: {identifier[0]}.{identifier[1]}"
        )

    test_question = (
        "Find customers who made high-value transactions"
    )

    result = link_question_to_schema(
        test_question,
        catalog
    )

    display_schema_linking_results(result)
