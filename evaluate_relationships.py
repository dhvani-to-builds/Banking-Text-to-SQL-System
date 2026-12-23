
from schema_linker import (
    load_semantic_catalog,
    link_question_to_schema
)


# --------------------------------------------------
# 1. GROUND-TRUTH RELATIONSHIPS
# --------------------------------------------------

TEST_CASES = [
    {
        "question": "Find customers who made high-value transactions",
        "expected_relationships": [
            (
                "accounts", "customer_id",
                "customers", "customer_id"
            ),
            (
                "accounts", "account_id",
                "transactions", "account_id"
            )
        ]
    },
    {
        "question": "Show all customer accounts",
        "expected_relationships": [
            (
                "accounts", "customer_id",
                "customers", "customer_id"
            )
        ]
    },
    {
        "question": "Find merchants receiving the highest transaction amounts",
        "expected_relationships": [
            (
                "merchants", "merchant_id",
                "transactions", "merchant_id"
            )
        ]
    },
    {
        "question": "Show customers belonging to each branch",
        "expected_relationships": [
            (
                "customers", "home_branch_id",
                "branches", "branch_id"
            )
        ]
    },
    {
        "question": "Find recent transactions above 50000",
        "expected_relationships": []
    },
    {
        "question": "Show customers with high risk levels",
        "expected_relationships": []
    },
    {
        "question": "Find accounts associated with recent payments",
        "expected_relationships": [
            (
                "accounts", "account_id",
                "transactions", "account_id"
            )
        ]
    },
    {
        "question": "Show transaction amounts for each merchant",
        "expected_relationships": [
            (
                "merchants", "merchant_id",
                "transactions", "merchant_id"
            )
        ]
    },
    {
        "question": "Find customers and their account details",
        "expected_relationships": [
            (
                "accounts", "customer_id",
                "customers", "customer_id"
            )
        ]
    },
    {
        "question": "Show transactions made through different payment channels",
        "expected_relationships": []
    }
]


# --------------------------------------------------
# 2. NORMALIZE RELATIONSHIPS
# --------------------------------------------------

def normalize_relationships(relationships):

    normalized = set()

    for relationship in relationships:

        normalized.add((
            relationship["source_table"],
            relationship["source_column"],
            relationship["target_table"],
            relationship["target_column"]
        ))

    return normalized


# --------------------------------------------------
# 3. CALCULATE METRICS
# --------------------------------------------------

def calculate_metrics(tp, fp, fn):

    precision = (
        tp / (tp + fp)
        if tp + fp > 0
        else 0
    )

    recall = (
        tp / (tp + fn)
        if tp + fn > 0
        else 0
    )

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall > 0
        else 0
    )

    return precision, recall, f1


# --------------------------------------------------
# 4. MAIN EVALUATION
# --------------------------------------------------

def run_relationship_evaluation():

    print("\n")
    print("=" * 65)
    print("BANKING RELATIONSHIP LINKER EVALUATION")
    print("=" * 65)

    catalog = load_semantic_catalog()

    total_tp = 0
    total_fp = 0
    total_fn = 0

    exact_matches = 0
    relationship_cases = 0

    for index, test_case in enumerate(TEST_CASES, start=1):

        question = test_case["question"]

        result = link_question_to_schema(
            question,
            catalog
        )

        expected = set(
            test_case["expected_relationships"]
        )

        predicted = normalize_relationships(
            result["relevant_relationships"]
        )

        tp = len(expected & predicted)
        fp = len(predicted - expected)
        fn = len(expected - predicted)

        precision, recall, f1 = calculate_metrics(
            tp, fp, fn
        )

        exact_match = expected == predicted

        total_tp += tp
        total_fp += fp
        total_fn += fn

        if exact_match:
            exact_matches += 1

        if expected or predicted:
            relationship_cases += 1

        print("\n")
        print("-" * 65)
        print(f"TEST CASE {index}")
        print("-" * 65)

        print("Question:", question)

        print("\nExpected Relationships:")

        for relationship in sorted(expected):
            print(" ", relationship)

        if not expected:
            print("  None")

        print("\nPredicted Relationships:")

        for relationship in sorted(predicted):
            print(" ", relationship)

        if not predicted:
            print("  None")

        print("\nTrue Positives:", tp)
        print("False Positives:", fp)
        print("False Negatives:", fn)

        print(f"Precision: {precision:.4f}")
        print(f"Recall: {recall:.4f}")
        print(f"F1-score: {f1:.4f}")

        print("Exact Match:", exact_match)

    # --------------------------------------------------
    # 5. OVERALL MICRO-AVERAGED METRICS
    # --------------------------------------------------

    precision, recall, f1 = calculate_metrics(
        total_tp,
        total_fp,
        total_fn
    )

    print("\n")
    print("=" * 65)
    print("OVERALL RELATIONSHIP EVALUATION")
    print("=" * 65)

    print("Total True Positives:", total_tp)
    print("Total False Positives:", total_fp)
    print("Total False Negatives:", total_fn)

    print(f"\nMicro Precision: {precision:.4f}")
    print(f"Micro Recall: {recall:.4f}")
    print(f"Micro F1-score: {f1:.4f}")

    print(
        "\nExact Match Accuracy:",
        round(exact_matches / len(TEST_CASES), 4)
    )

    print(
        "Exact Matches:",
        exact_matches,
        "/",
        len(TEST_CASES)
    )

    print(
        "Cases containing expected or predicted relationships:",
        relationship_cases
    )

    print("\nRELATIONSHIP EVALUATION COMPLETED")
    print("=" * 65)


if __name__ == "__main__":
    run_relationship_evaluation()
