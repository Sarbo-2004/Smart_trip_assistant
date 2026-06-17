def validator_node(state):
    issues = []

    if not state.get("activity_options"):
        issues.append("No activities were generated.")

    if not state.get("transport_plan"):
        issues.append("Transport plan is missing.")

    if not state.get("budget_allocation"):
        issues.append("Budget allocation is missing.")

    if state.get("weather_alert"):
        issues.append(
            "Weather alert detected. Itinerary should be adjusted to reduce risky outdoor movement."
        )

    if state.get("budget_status") == "not_feasible":
        issues.append(
            "Budget feasibility check failed. Trip should be replanned with cheaper stay, fewer paid activities, or reduced movement."
        )

    budget_issues = state.get("budget_issues", [])

    if budget_issues:
        for issue in budget_issues:
            issues.append(f"Budget issue: {issue}")

    if issues:
        state["validation_status"] = "needs_review"
    else:
        state["validation_status"] = "valid"

    state["validation_issues"] = issues

    return state
