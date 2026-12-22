
def detect_ambiguity(question):

    question = question.lower().strip()

    ambiguous_words = {
        "largest": "Do you mean the highest transaction amount or the largest total transaction volume?",
        "recent": "Do you mean transactions from the last 7 days, 30 days, or another period?",
        "high": "What transaction amount should be considered high?",
        "low": "What transaction amount should be considered low?",
        "best": "Do you mean the highest balance, most transactions, or something else?",
        "active": "Do you mean accounts with recent transactions or accounts with active status?"
    }

    detected = []

    for word, clarification in ambiguous_words.items():

        if word in question.split():

            detected.append({
                "word": word,
                "clarification_question": clarification
            })

    if detected:
        return {
            "is_ambiguous": True,
            "details": detected
        }

    return {
        "is_ambiguous": False,
        "details": []
    }


if __name__ == "__main__":

    user_question = input("Enter your banking question: ")

    result = detect_ambiguity(user_question)

    print("\nAMBIGUITY DETECTION RESULT")
    print("--------------------------")

    print("Is ambiguous:", result["is_ambiguous"])

    if result["is_ambiguous"]:

        for item in result["details"]:
            print("\nAmbiguous word:", item["word"])
            print("Clarification:", item["clarification_question"])

    else:
        print("No ambiguity detected.")
