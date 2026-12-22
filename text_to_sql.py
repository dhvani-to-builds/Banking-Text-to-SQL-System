

import re
from difflib import get_close_matches
def correct_spelling(question):

    banking_terms = [
        "transaction",
        "customer",
        "account",
        "merchant",
        "branch"
    ]

    words = question.split()

    corrected_words = []

    for word in words:

        matches = get_close_matches(
            word,
            banking_terms,
            n=1,
            cutoff=0.7
        )

        if matches:
            corrected_words.append(matches[0])
        else:
            corrected_words.append(word)

    return " ".join(corrected_words)


def generate_sql(question):

    question = question.lower().strip()
    question = re.sub(r"\s+", " ", question)
    question = correct_spelling(question)

    if "transaction" in question:

        if "last 7 days" in question:
            days = 7

        elif "last 30 days" in question:
            days = 30

        elif "last 90 days" in question:
            days = 90

        else:
            days = None

        if days is not None:

            return f"""
                SELECT *
                FROM transactions
                WHERE posted_at >= (
                    SELECT MAX(posted_at) FROM transactions
                ) - INTERVAL '{days}' DAY
                AND posted_at <= (
                    SELECT MAX(posted_at) FROM transactions
                )
                ORDER BY posted_at DESC;
            """

        return """
            SELECT *
            FROM transactions
            ORDER BY posted_at DESC;
        """

    elif "customer" in question:
        return "SELECT * FROM customers;"

    elif "account" in question:
        return "SELECT * FROM accounts;"

    elif "merchant" in question:
        return "SELECT * FROM merchants;"

    elif "branch" in question:
        return "SELECT * FROM branches;"

    else:
        return None


if __name__ == "__main__":

    print("BANKING TEXT-TO-SQL SYSTEM")
    print("--------------------------")

    user_question = input("\nEnter your banking question: ")

    sql_query = generate_sql(user_question)

    if sql_query:
        print("\nGenerated SQL Query:")
        print(sql_query)
    else:
        print("\nSorry! I could not understand your question.")
