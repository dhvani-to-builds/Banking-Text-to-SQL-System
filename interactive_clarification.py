

def ask_clarification(question, choice=None):

    question = question.lower().strip()

    if "recent" in question:

        options = {
            "1": "last 7 days",
            "2": "last 30 days",
            "3": "last 90 days"
        }

        if choice is None:
            return {
                "needs_clarification": True,
                "original_question": question,
                "clarification_question": "Do you mean transactions from:",
                "options": list(options.values())
            }

        if str(choice) not in options:
            return {
                "error": "Invalid choice. Please select 1, 2, or 3."
            }

        period = options[str(choice)]

        updated_question = question.replace("recent", period)

        return {
            "needs_clarification": False,
            "original_question": question,
            "user_clarification": period,
            "updated_question": updated_question
        }

    return {
        "needs_clarification": False,
        "original_question": question,
        "user_clarification": None,
        "updated_question": question
    }
