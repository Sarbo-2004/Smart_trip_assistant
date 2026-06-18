def clarification_node(state):
    missing = state.get("missing_fields", [])

    # If planner already created a custom clarification question, preserve it.
    existing_question = state.get("clarification_question", "")

    if existing_question and not missing:
        return state

    if "llm_extraction_failed" in missing:
        error = state.get("llm_extraction_error", "Unknown Gemini extraction error.")

        state["clarification_question"] = (
            "I could not extract the trip details because Gemini extraction failed.\n\n"
            "**Error details:**\n\n"
            f"{error}\n\n"
            "**Please check:**\n"
            "- GEMINI_API_KEY is present in your .env file\n"
            "- GEMINI_MODEL is valid\n"
            "- Internet connection is working\n"
            "- Gemini quota/API access is available"
        )

        state["awaiting_clarification_for"] = "llm_extraction_failed"
        return state

    questions = {
        "destination": "Which destination would you like to visit?",
        "origin_city": "What is your starting city?",
        "travel_time": "When are you planning to travel? Please share the month or travel dates.",
        "duration": "How many days is the trip?",
        "budget": "What is your total budget for the trip?",
        "travelers": "How many people are travelling?"
    }

    required_questions = []

    for field in missing:
        question = questions.get(field)

        if question and question not in required_questions:
            required_questions.append(question)

    if required_questions:
        state["clarification_question"] = (
            "I need a few details before planning:\n\n"
            + "\n".join(f"- {question}" for question in required_questions)
        )

        state["awaiting_clarification_for"] = missing[0] if missing else ""

    else:
        # Do not clear an existing planner-generated question.
        if not existing_question:
            state["clarification_question"] = ""
            state["awaiting_clarification_for"] = ""

    return state