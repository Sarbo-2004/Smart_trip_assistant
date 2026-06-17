from tools.cost_tool import calculate_budget
from services.llm import llm_json


def budget_agent_node(state):
    result = calculate_budget(
        total_budget=state.get("budget"),
        duration=state.get("duration"),
        travelers=state.get("travelers"),
        travel_style=state.get("travel_style"),
        weather_alert=state.get("weather_alert", False)
    )

    state["budget_allocation"] = result.get("budget_allocation", {})
    state["budget_status"] = result.get("budget_status", "")
    state["budget_feasible"] = result.get("budget_feasible", False)
    state["budget_issues"] = result.get("budget_issues", [])
    state["tradeoffs"] = result.get("tradeoffs", [])

    prompt = f"""
Return only valid JSON.

You are a Budget Agent for a smart trip planning assistant.

Explain budget feasibility and practical trade-offs.

Trip details:
Destination: {state.get("destination")}
Duration: {state.get("duration")}
Travelers: {state.get("travelers")}
Budget: {state.get("budget")}
Budget type: {state.get("budget_type")}
Per head budget: {state.get("per_head_budget")}
Travel style: {state.get("travel_style")}

Budget allocation:
{state.get("budget_allocation")}

Budget status:
{state.get("budget_status")}

Budget feasible:
{state.get("budget_feasible")}

Budget issues:
{state.get("budget_issues")}

Weather alert:
{state.get("weather_alert")}

Weather alerts:
{state.get("weather_alerts")}

Transport warnings:
{state.get("transport_warnings")}

Return exactly this JSON schema:
{{
  "budget_explanation": "short explanation",
  "tradeoffs": ["tradeoff1", "tradeoff2"]
}}
"""

    llm_result = llm_json(prompt)

    if isinstance(llm_result, dict):
        if llm_result.get("tradeoffs"):
            state["tradeoffs"] = llm_result.get("tradeoffs")

        if llm_result.get("budget_explanation"):
            state["budget_explanation"] = llm_result.get("budget_explanation")
        else:
            state["budget_explanation"] = build_budget_explanation(state)
    else:
        state["budget_explanation"] = build_budget_explanation(state)

    return state


def build_budget_explanation(state):
    budget_status = state.get("budget_status", "")
    budget_issues = state.get("budget_issues", [])
    budget = state.get("budget")
    duration = state.get("duration")
    travelers = state.get("travelers")

    if budget_status == "not_feasible":
        return (
            f"The budget of INR {budget} for {duration} days and {travelers} traveler(s) "
            "is not fully feasible based on the category-wise limits. The trip should be replanned "
            "with cheaper stays, fewer paid activities, and reduced local movement."
        )

    if budget_status == "feasible_with_constraints":
        return (
            f"The budget of INR {budget} can work, but only with constraints. "
            "The plan should control stay, transport, food, and activity spending carefully."
        )

    if budget_status == "feasible":
        return (
            f"The budget of INR {budget} is feasible for {duration} days and {travelers} traveler(s) "
            "based on the current allocation."
        )

    if budget_issues:
        return "Budget has constraints that should be considered while finalizing the itinerary."

    return "Budget allocation has been calculated using the available trip details."