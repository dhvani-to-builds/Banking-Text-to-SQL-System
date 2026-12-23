
from schema_linker import (
    load_semantic_catalog,
    link_question_to_schema,
    display_schema_linking_results
)


# --------------------------------------------------
# INDEPENDENT BANKING GENERALIZATION TEST QUESTIONS
# --------------------------------------------------

GENERALIZATION_QUESTIONS = [

    "Which clients have performed large monetary transfers?",

    "List payment records along with the businesses that received them.",

    "Identify bank accounts belonging to customers classified as high risk.",

    "Which branches are associated with the largest number of clients?",

    "Find cash withdrawals processed through mobile banking.",

    "Show the businesses involved in customer purchases.",

    "Identify customers whose accounts have recent financial activity.",

    "Find the different transaction methods used by account holders.",

    "List customers and the branches where their accounts are registered.",

    "Which accounts have experienced the highest-value financial movements?"

]


# --------------------------------------------------
# RUN GENERALIZATION TESTS
# --------------------------------------------------

def run_generalization_tests():

    catalog = load_semantic_catalog()

    print("\nBANKING SCHEMA GENERALIZATION EVALUATION")
    print("=" * 65)

    print(f"\nTotal independent questions: {len(GENERALIZATION_QUESTIONS)}")

    for index, question in enumerate(GENERALIZATION_QUESTIONS, start=1):

        print("\n" + "=" * 65)
        print(f"GENERALIZATION TEST {index}")
        print("=" * 65)

        print("\nQuestion:")
        print(question)

        result = link_question_to_schema(question, catalog)

        display_schema_linking_results(result)


if __name__ == "__main__":
    run_generalization_tests()
