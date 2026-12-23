
from schema_linker import (
    load_semantic_catalog,
    link_question_to_schema
)


# --------------------------------------------------
# 1. GROUND-TRUTH TEST DATA
# --------------------------------------------------

TEST_CASES = [
    {
        "question": "Find customers who made high-value transactions",
        "expected_concepts": [
            "customer_identifier",
            "transaction_identifier",
            "transaction_amount"
        ],
        "expected_tables": [
            "customers",
            "transactions"
        ]
    },
    {
        "question": "Show all customer accounts",
        "expected_concepts": [
            "customer_identifier",
            "account_identifier"
        ],
        "expected_tables": [
            "customers",
            "accounts"
        ]
    },
    {
        "question": "Find merchants receiving the highest transaction amounts",
        "expected_concepts": [
            "merchant_identifier",
            "transaction_identifier",
            "transaction_amount"
        ],
        "expected_tables": [
            "merchants",
            "transactions"
        ]
    },
    {
        "question": "Show customers belonging to each branch",
        "expected_concepts": [
            "customer_identifier",
            "branch_identifier"
        ],
        "expected_tables": [
            "customers",
            "branches"
        ]
    },
    {
        "question": "Find recent transactions above 50000",
        "expected_concepts": [
            "transaction_identifier",
            "transaction_date",
            "transaction_amount"
        ],
        "expected_tables": [
            "transactions"
        ]
    },
    {
        "question": "Show customers with high risk levels",
        "expected_concepts": [
            "customer_identifier",
            "customer_risk_level"
        ],
        "expected_tables": [
            "customers"
        ]
    },
    {
        "question": "Find accounts associated with recent payments",
        "expected_concepts": [
            "account_identifier",
            "transaction_identifier",
            "transaction_date"
        ],
        "expected_tables": [
            "accounts",
            "transactions"
        ]
    },
    {
        "question": "Show transaction amounts for each merchant",
        "expected_concepts": [
            "transaction_identifier",
            "transaction_amount",
            "merchant_identifier"
        ],
        "expected_tables": [
            "merchants",
            "transactions"
        ]
    },
    {
        "question": "Find customers and their account details",
        "expected_concepts": [
            "customer_identifier",
            "account_identifier"
        ],
        "expected_tables": [
            "customers",
            "accounts"
        ]
    },
    {
        "question": "Show transactions made through different payment channels",
        "expected_concepts": [
            "transaction_identifier",
            "transaction_channel"
        ],
        "expected_tables": [
            "transactions"
        ]
    }
]


# --------------------------------------------------
# 2. METRIC CALCULATION
# --------------------------------------------------

def calculate_metrics(true_positive, false_positive, false_negative):

    precision = (
        true_positive / (true_positive + false_positive)
        if true_positive + false_positive > 0
        else 0
    )

    recall = (
        true_positive / (true_positive + false_negative)
        if true_positive + false_negative > 0
        else 0
    )

    f1_score = (
        2 * precision * recall / (precision + recall)
        if precision + recall > 0
        else 0
    )

    return {
        "precision": precision,
        "recall": recall,
        "f1_score": f1_score
    }


# --------------------------------------------------
# 3. EVALUATE CONCEPT AND TABLE PREDICTIONS
# --------------------------------------------------

def evaluate_predictions(expected, predicted):

    expected = set(expected)
    predicted = set(predicted)

    true_positive = len(expected & predicted)
    false_positive = len(predicted - expected)
    false_negative = len(expected - predicted)

    metrics = calculate_metrics(
        true_positive,
        false_positive,
        false_negative
    )

    return {
        **metrics,
        "true_positive": true_positive,
        "false_positive": false_positive,
        "false_negative": false_negative,
        "exact_match": expected == predicted
    }


# --------------------------------------------------
# 4. MAIN EVALUATION
# --------------------------------------------------

def run_evaluation():

    print("\n")
    print("=" * 65)
    print("BANKING SCHEMA LINKER AUTOMATED EVALUATION")
    print("=" * 65)

    catalog = load_semantic_catalog()

    concept_results = []
    table_results = []

    total_questions = len(TEST_CASES)

    for index, test_case in enumerate(TEST_CASES, start=1):

        question = test_case["question"]

        result = link_question_to_schema(
            question,
            catalog
        )

        concept_metrics = evaluate_predictions(
            test_case["expected_concepts"],
            result["matched_concepts"]
        )

        table_metrics = evaluate_predictions(
            test_case["expected_tables"],
            result["relevant_tables"]
        )

        concept_results.append(concept_metrics)
        table_results.append(table_metrics)

        print("\n")
        print("-" * 65)
        print(f"TEST CASE {index}")
        print("-" * 65)

        print("Question:", question)

        print("\nConcept Evaluation:")
        print("Expected:", test_case["expected_concepts"])
        print("Predicted:", result["matched_concepts"])

        print(
            f"Precision: {concept_metrics['precision']:.4f}"
        )

        print(
            f"Recall: {concept_metrics['recall']:.4f}"
        )

        print(
            f"F1-score: {concept_metrics['f1_score']:.4f}"
        )

        print(
            "Exact Match:",
            concept_metrics["exact_match"]
        )

        print("\nTable Evaluation:")
        print("Expected:", test_case["expected_tables"])
        print("Predicted:", result["relevant_tables"])

        print(
            f"Precision: {table_metrics['precision']:.4f}"
        )

        print(
            f"Recall: {table_metrics['recall']:.4f}"
        )

        print(
            f"F1-score: {table_metrics['f1_score']:.4f}"
        )

        print(
            "Exact Match:",
            table_metrics["exact_match"]
        )

    # --------------------------------------------------
    # 5. OVERALL RESULTS
    # --------------------------------------------------

    def average_metric(results, metric):

        return sum(
            result[metric] for result in results
        ) / len(results)

    print("\n")
    print("=" * 65)
    print("OVERALL EVALUATION RESULTS")
    print("=" * 65)

    print("\nCONCEPT DETECTION")

    print(
        "Average Precision:",
        round(average_metric(concept_results, "precision"), 4)
    )

    print(
        "Average Recall:",
        round(average_metric(concept_results, "recall"), 4)
    )

    print(
        "Average F1-score:",
        round(average_metric(concept_results, "f1_score"), 4)
    )

    print(
        "Exact Match Accuracy:",
        round(
            sum(r["exact_match"] for r in concept_results)
            / total_questions,
            4
        )
    )

    print("\nTABLE SELECTION")

    print(
        "Average Precision:",
        round(average_metric(table_results, "precision"), 4)
    )

    print(
        "Average Recall:",
        round(average_metric(table_results, "recall"), 4)
    )

    print(
        "Average F1-score:",
        round(average_metric(table_results, "f1_score"), 4)
    )

    print(
        "Exact Match Accuracy:",
        round(
            sum(r["exact_match"] for r in table_results)
            / total_questions,
            4
        )
    )

    print("\nTotal Questions Evaluated:", total_questions)

    print("\nEVALUATION COMPLETED")
    print("=" * 65)


if __name__ == "__main__":
    run_evaluation()
