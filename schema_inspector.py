
from pathlib import Path
import duckdb


# --------------------------------------------------
# 1. AUTOMATIC DATABASE SCHEMA DISCOVERY
# --------------------------------------------------

def inspect_database(database_path):

    database_path = Path(database_path)

    if not database_path.exists():
        raise FileNotFoundError(
            f"Database not found: {database_path}"
        )

    connection = duckdb.connect(
        str(database_path),
        read_only=True
    )

    try:
        tables = connection.execute(
            "SHOW TABLES"
        ).fetchall()

        schema_info = {}

        for table_row in tables:

            table_name = table_row[0]

            columns = connection.execute(
                f'DESCRIBE "{table_name}"'
            ).fetchall()

            schema_info[table_name] = [
                {
                    "column_name": column[0],
                    "data_type": column[1]
                }
                for column in columns
            ]

        return schema_info

    finally:
        connection.close()


# --------------------------------------------------
# 2. DETECT RELATIONSHIPS USING MATCHING COLUMN NAMES
# --------------------------------------------------

def discover_relationships(schema_info):

    relationships = []
    seen_relationships = set()

    for table_a, columns_a in schema_info.items():

        for table_b, columns_b in schema_info.items():

            if table_a == table_b:
                continue

            for column_a in columns_a:

                for column_b in columns_b:

                    name_a = column_a["column_name"].lower()
                    name_b = column_b["column_name"].lower()

                    if (
                        name_a == name_b
                        and name_a.endswith("_id")
                        and column_a["data_type"] == column_b["data_type"]
                    ):

                        relationship_key = tuple(sorted([
                            f"{table_a}.{name_a}",
                            f"{table_b}.{name_b}"
                        ]))

                        if relationship_key not in seen_relationships:

                            seen_relationships.add(relationship_key)

                            relationships.append({
                                "table_1": table_a,
                                "column_1": name_a,
                                "table_2": table_b,
                                "column_2": name_b
                            })

    return relationships


# --------------------------------------------------
# 3. INSPECT ACTUAL FOREIGN-KEY CONSTRAINTS
# --------------------------------------------------

def inspect_foreign_key_constraints(database_path):

    connection = duckdb.connect(
        str(database_path),
        read_only=True
    )

    try:
        constraints = connection.execute("""
            SELECT
                table_name,
                constraint_type,
                constraint_text
            FROM duckdb_constraints()
            WHERE constraint_type = 'FOREIGN KEY'
        """).fetchall()

        return constraints

    finally:
        connection.close()


# --------------------------------------------------
# 4. DETECT RELATIONSHIPS USING COLUMN-NAME PATTERNS
# --------------------------------------------------

def discover_semantic_relationships(schema_info):

    relationships = []
    seen_relationships = set()

    for source_table, source_columns in schema_info.items():

        for target_table, target_columns in schema_info.items():

            if source_table == target_table:
                continue

            for source_column in source_columns:

                source_name = source_column["column_name"].lower()

                if not source_name.endswith("_id"):
                    continue

                target_name = source_name.split("_")[-2] + "_id"

                for target_column in target_columns:

                    if (
                        target_column["column_name"].lower() == target_name
                        and source_column["data_type"] == target_column["data_type"]
                    ):

                        relationship_key = tuple(sorted([
                            f"{source_table}.{source_name}",
                            f"{target_table}.{target_name}"
                        ]))

                        if relationship_key not in seen_relationships:

                            seen_relationships.add(relationship_key)

                            relationships.append({
                                "source_table": source_table,
                                "source_column": source_name,
                                "target_table": target_table,
                                "target_column": target_name
                            })

    return relationships


# --------------------------------------------------
# 5. VALIDATE RELATIONSHIPS USING ACTUAL DATABASE DATA
# --------------------------------------------------

def validate_relationship_with_data(
    database_path,
    source_table,
    source_column,
    target_table,
    target_column
):

    def quote_identifier(name):
        return '"' + name.replace('"', '""') + '"'

    connection = duckdb.connect(
        str(database_path),
        read_only=True
    )

    try:

        query = f"""
            SELECT
                COUNT(*) AS total_values,
                COUNT(target.value) AS matched_values

            FROM (
                SELECT DISTINCT
                    {quote_identifier(source_column)} AS value
                FROM {quote_identifier(source_table)}
                WHERE {quote_identifier(source_column)} IS NOT NULL
            ) AS source

            LEFT JOIN (
                SELECT DISTINCT
                    {quote_identifier(target_column)} AS value
                FROM {quote_identifier(target_table)}
                WHERE {quote_identifier(target_column)} IS NOT NULL
            ) AS target

            ON source.value = target.value
        """

        result = connection.execute(query).fetchone()

        total_values = result[0]
        matched_values = result[1]

        if total_values == 0:
            percentage = 0
        else:
            percentage = (
                matched_values / total_values
            ) * 100

        return {
            "total_values": total_values,
            "matched_values": matched_values,
            "match_percentage": round(percentage, 2)
        }

    finally:
        connection.close()


# --------------------------------------------------
# 6. AUTOMATIC COLUMN DATA PROFILING
# --------------------------------------------------

def profile_database(database_path, schema_info):

    connection = duckdb.connect(
        str(database_path),
        read_only=True
    )

    profiles = {}

    def quote_identifier(name):
        return '"' + name.replace('"', '""') + '"'

    try:

        for table_name, columns in schema_info.items():

            profiles[table_name] = {}

            for column in columns:

                column_name = column["column_name"]

                table_identifier = quote_identifier(table_name)
                column_identifier = quote_identifier(column_name)

                statistics = connection.execute(
                    f"""
                    SELECT
                        COUNT(*) AS total_rows,
                        COUNT({column_identifier}) AS non_null_values,
                        COUNT(DISTINCT {column_identifier}) AS distinct_values
                    FROM {table_identifier}
                    """
                ).fetchone()

                sample_values = connection.execute(
                    f"""
                    SELECT DISTINCT {column_identifier}
                    FROM {table_identifier}
                    WHERE {column_identifier} IS NOT NULL
                    LIMIT 5
                    """
                ).fetchall()

                profiles[table_name][column_name] = {
                    "data_type": column["data_type"],
                    "total_rows": statistics[0],
                    "non_null_values": statistics[1],
                    "distinct_values": statistics[2],
                    "sample_values": [
                        str(value[0]) for value in sample_values
                    ]
                }

        return profiles

    finally:
        connection.close()


# --------------------------------------------------
# 7. AUTOMATIC BANKING CONCEPT DETECTION
# --------------------------------------------------

def detect_banking_concepts(profiles):

    concept_patterns = {

        "customer_identifier": [
            "customer_id",
            "client_id",
            "customer_number",
            "client_number"
        ],

        "account_identifier": [
            "account_id",
            "account_number",
            "account_no",
            "acct_id",
            "acct_number",
            "acct_no",
            "bank_account_id",
            "bank_account_number",
            "iban"
        ],

        "transaction_identifier": [
            "transaction_id",
            "txn_id",
            "transaction_number",
            "txn_number",
            "transaction_no",
            "txn_no",
            "payment_id",
            "payment_reference",
            "transfer_id",
            "reference_number",
            "reference_id"
        ],

        "transaction_direction": [
            "direction",
            "transaction_direction",
            "txn_direction",
            "debit_credit",
            "debit_credit_flag",
            "payment_direction",
            "flow_type"
        ],

        "transaction_status": [
            "status",
            "transaction_status",
            "txn_status",
            "payment_status",
            "transfer_status",
            "processing_status",
            "settlement_status",
            "result_status"
        ],

        "transaction_type": [
            "transaction_type",
            "txn_type",
            "payment_type",
            "transfer_type",
            "operation_type",
            "transaction_category",
            "txn_category"
        ],

        "account_type": [
            "account_type",
            "acct_type",
            "bank_account_type",
            "account_category",
            "account_class",
            "product_type"
        ],

        "transaction_channel": [
            "channel",
            "transaction_channel",
            "txn_channel",
            "payment_channel",
            "transfer_channel",
            "transaction_method",
            "payment_method",
            "access_channel"
        ],

        "interest_rate": [
            "interest_rate",
            "annual_interest_rate",
            "apr",
            "apy",
            "loan_interest_rate",
            "deposit_interest_rate",
            "rate_of_interest"
        ],

        "currency": [
            "currency",
            "currency_code",
            "currency_type",
            "ccy",
            "account_currency",
            "transaction_currency",
            "payment_currency"
        ],

        "customer_risk_level": [
            "risk_band",
            "risk_level",
            "customer_risk",
            "risk_category",
            "risk_rating",
            "credit_risk",
            "risk_classification"
        ],

        "transaction_amount": [
            "amount",
            "txn_amount",
            "transaction_amount",
            "transaction_value",
            "txn_value",
            "payment_amount",
            "payment_value",
            "transfer_amount",
            "debit_amount",
            "credit_amount",
            "transaction_sum"
        ],

        "account_balance": [
            "balance",
            "current_balance",
            "available_balance",
            "available_funds",
            "account_balance",
            "ledger_balance",
            "closing_balance",
            "opening_balance",
            "remaining_balance"
        ],

        "transaction_date": [
            "posted_at",
            "transaction_date",
            "txn_date",
            "transaction_timestamp",
            "transaction_time",
            "posted_date",
            "posting_date",
            "payment_date",
            "transfer_date",
            "value_date",
            "created_at",
            "processed_at"
        ],

        "customer_name": [
            "customer_name",
            "client_name",
            "full_name",
            "name",
            "account_holder_name",
            "holder_name",
            "customer_full_name",
            "client_full_name",
            "borrower_name",
            "depositor_name"
        ],

        "customer_first_name": [
            "first_name",
            "customer_first_name",
            "client_first_name",
            "given_name",
            "forename"
        ],

        "customer_last_name": [
            "last_name",
            "customer_last_name",
            "client_last_name",
            "surname",
            "family_name"
        ],

        "merchant_identifier": [
            "merchant_id",
            "merchant_number",
            "merchant_code",
            "payee_id",
            "vendor_id",
            "beneficiary_id",
            "business_id"
        ],

        "branch_identifier": [
            "branch_id",
            "branch_number",
            "branch_code",
            "branch_no",
            "bank_branch_id",
            "bank_branch_code",
            "ifsc_branch_code"
        ]
    }

    data_type_patterns = {

        "transaction_amount": [
            "DECIMAL",
            "NUMERIC",
            "DOUBLE",
            "FLOAT",
            "REAL"
        ],

        "transaction_date": [
            "DATE",
            "TIMESTAMP"
        ]
    }

    detected_concepts = {}

    for table_name, columns in profiles.items():

        for column_name, details in columns.items():

            normalized_name = column_name.lower().strip()
            actual_data_type = details["data_type"].upper()

            matched_concept = None
            detection_method = None

            # First, check column-name evidence.

            for concept, possible_names in concept_patterns.items():

                if normalized_name in possible_names:

                    matched_concept = concept
                    detection_method = "column_name"
                    break

            # Skip columns without a recognized concept.

            if matched_concept is None:
                continue

            # Calculate heuristic confidence score.

            confidence_score = 0.90

            if matched_concept in data_type_patterns:

                possible_types = data_type_patterns[matched_concept]

                if any(
                    actual_data_type.startswith(data_type)
                    for data_type in possible_types
                ):

                    confidence_score = 0.95

                else:
                    confidence_score = 0.65

            detected_concepts.setdefault(
                table_name, {}
            )[column_name] = {

                "concept": matched_concept,
                "detection_method": detection_method,
                "confidence_score": confidence_score,
                "data_type": details["data_type"],
                "sample_values": details["sample_values"]
            }

    return detected_concepts


# --------------------------------------------------
# 8. MAIN TESTING SECTION
# --------------------------------------------------

if __name__ == "__main__":

    project_folder = Path(__file__).resolve().parent

    database_path = (
        project_folder / "database" / "banking.duckdb"
    )

    print("AUTOMATIC DATABASE SCHEMA INSPECTION")
    print("------------------------------------")

    # Discover database schema

    schema = inspect_database(database_path)

    # Display tables and columns

    for table_name, columns in schema.items():

        print(f"\nTable: {table_name}")

        for column in columns:

            print(
                f"  {column['column_name']} "
                f"({column['data_type']})"
            )

    # Inspect actual foreign keys

    foreign_keys = inspect_foreign_key_constraints(database_path)

    print("\nACTUAL FOREIGN KEY CONSTRAINTS")
    print("--------------------------------")

    if foreign_keys:

        for foreign_key in foreign_keys:
            print(foreign_key)

    else:
        print("No foreign-key constraints found.")

    # Discover matching column relationships

    relationships = discover_relationships(schema)

    print("\nDISCOVERED POTENTIAL RELATIONSHIPS")
    print("---------------------------------")

    for relationship in relationships:

        print(
            f"{relationship['table_1']}.{relationship['column_1']}"
            f" <--> "
            f"{relationship['table_2']}.{relationship['column_2']}"
        )

    # Discover semantic relationships

    semantic_relationships = discover_semantic_relationships(schema)

    print("\nDISCOVERED SEMANTIC RELATIONSHIPS")
    print("---------------------------------")

    for relationship in semantic_relationships:

        print(
            f"{relationship['source_table']}.{relationship['source_column']}"
            f" --> "
            f"{relationship['target_table']}.{relationship['target_column']}"
        )

    # Validate relationships using actual database data

    print("\nDATA-BASED RELATIONSHIP VALIDATION")
    print("---------------------------------")

    for relationship in semantic_relationships:

        result = validate_relationship_with_data(
            database_path,
            relationship["source_table"],
            relationship["source_column"],
            relationship["target_table"],
            relationship["target_column"]
        )

        print(
            f"\n{relationship['source_table']}."
            f"{relationship['source_column']} --> "
            f"{relationship['target_table']}."
            f"{relationship['target_column']}"
        )

        print(f"Total distinct values: {result['total_values']}")
        print(f"Matched values: {result['matched_values']}")
        print(f"Match percentage: {result['match_percentage']}%")

    # Automatically profile database columns

    profiles = profile_database(database_path, schema)

    print("\nAUTOMATIC COLUMN DATA PROFILING")
    print("--------------------------------")

    for table_name, columns in profiles.items():

        print(f"\nTable: {table_name}")

        for column_name, details in columns.items():

            print(f"\n  Column: {column_name}")
            print(f"  Data type: {details['data_type']}")
            print(f"  Total rows: {details['total_rows']}")
            print(f"  Non-null values: {details['non_null_values']}")
            print(f"  Distinct values: {details['distinct_values']}")
            print(f"  Sample values: {details['sample_values']}")

    # Detect banking concepts automatically

    detected_concepts = detect_banking_concepts(profiles)

    print("\nAUTOMATIC BANKING CONCEPT DETECTION")
    print("-----------------------------------")

    for table_name, columns in detected_concepts.items():

        print(f"\nTable: {table_name}")

        for column_name, details in columns.items():

            print(f"\n  Column: {column_name}")
            print(f"  Detected concept: {details['concept']}")
            print(f"  Detection method: {details['detection_method']}")
            print(f"  Confidence score: {details['confidence_score']}")
            print(f"  Data type: {details['data_type']}")
            print(f"  Sample values: {details['sample_values']}")
