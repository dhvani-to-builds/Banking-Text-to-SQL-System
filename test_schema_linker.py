
from schema_linker import (
    load_semantic_catalog,
    link_question_to_schema,
    display_schema_linking_results
)


# --------------------------------------------------
# 1. LOAD SEMANTIC CATALOG
# --------------------------------------------------

catalog = load_semantic_catalog()


# --------------------------------------------------
# 2. BANKING TEST QUESTIONS
# --------------------------------------------------

test_questions = [

    "Find customers who made high-value transactions",

    "Show all customer accounts",

    "Find merchants receiving the highest transaction amounts",

    "Show customers belonging to each branch",

    "Find recent transactions above 50000",

    "Show customers with high risk levels",

    "Find accounts associated with recent payments",

    "Show transaction amounts for each merchant",

    "Find customers and their account details",

    "Show transactions made through different payment channels"

]


# --------------------------------------------------
# 3. RUN SCHEMA LINKING TESTS
# --------------------------------------------------

print("\nBANKING SCHEMA LINKER EVALUATION")
print("================================")

for index, question in enumerate(test_questions, start=1):

    print("\n\n")
    print("=" * 65)

    print(f"TEST CASE {index}")

    print("=" * 65)

    result = link_question_to_schema(
        question,
        catalog
    )

    display_schema_linking_results(result)


# --------------------------------------------------
# 4. TEST SUMMARY
# --------------------------------------------------

print("\n\n")
print("=" * 65)

print("SCHEMA LINKER TESTING COMPLETED")

print("=" * 65)

print(f"Total questions tested: {len(test_questions)}")
