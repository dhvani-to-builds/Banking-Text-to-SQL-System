
import re

def understand_question(question):

    # Convert question to lowercase
    cleaned_question = question.lower().strip()

    # Remove unnecessary spaces
    cleaned_question = re.sub(r"\s+", " ", cleaned_question)

    # Identify important banking keywords
    banking_keywords = [
        "customer",
        "account",
        "transaction",
        "merchant",
        "branch",
        "balance",
        "deposit",
        "withdrawal",
        "payment",
        "transfer"
    ]

    detected_keywords = []

    for keyword in banking_keywords:
        if keyword in cleaned_question:
            detected_keywords.append(keyword)

    return {
        "original_question": question,
        "cleaned_question": cleaned_question,
        "detected_keywords": detected_keywords
    }


if __name__ == "__main__":

    question = input("Enter your banking question: ")

    result = understand_question(question)

    print("\nQUESTION UNDERSTANDING RESULT")
    print("--------------------------------")

    print("Original question:", result["original_question"])
    print("Cleaned question:", result["cleaned_question"])
    print("Detected keywords:", result["detected_keywords"])
