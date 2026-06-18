from tools.cost_tool import calculate_budget
from services.llm import llm_json


def budget_agent_node(state):
    result = calculate_budget(
    
    total_budget=state.get("budget"),
    duration=state.get("duration"),
    travelers=state.get("travelers"),
    travel_style=state.get("travel_style"),
    weather_alert=state.get("weather_alert", False),
    budget_mode=state.get("budget_mode") or "fixed"

    )

    state["budget_allocation"] = result.get("budget_allocation", {})
    state["budget_status"] = result.get("budget_status", "")
    state["budget_feasible"] = result.get("budget_feasible", False)
    state["budget_issues"] = result.get("budget_issues", [])
    state["minimum_recommended_budget"] = result.get("minimum_recommended_budget", 0)
    state["budget_gap"] = result.get("budget_gap", 0)
    state["tradeoffs"] = result.get("tradeoffs", [])
    state["budget_agent_done"] = True

    budget_status = state.get("budget_status")

    if budget_status == "not_feasible":
        state["budget_action"] = "stop_and_ask_user"
        state["replanning_required"] = True
        state["replanning_suggestions"] = [
            "Increase budget",
            "Reduce trip duration",
            "Limit trip to one city or nearby region",
            "Remove paid activities",
            "Use cheaper stays and local transport"
        ]

    elif budget_status == "feasible_with_constraints":
        state["budget_action"] = "continue_with_constraints"
        state["replanning_required"] = False
        state["replanning_suggestions"] = [
            "Keep budget stays",
            "Limit paid activities",
            "Avoid unnecessary long-distance movement",
            "Keep itinerary compact"
        ]

    else:
        state["budget_action"] = "continue"
        state["replanning_required"] = False
        state["replanning_suggestions"] = []

    prompt = f"""
Return only valid JSON.

You are a Budget Agent for a smart trip planning assistant.

Your job is not just to divide budget.
Your job is to decide whether the trip should continue, continue with constraints, or stop and ask the user to revise constraints.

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

Minimum recommended budget:
{state.get("minimum_recommended_budget")}

Budget gap:
{state.get("budget_gap")}

Budget action:
{state.get("budget_action")}

Weather alert:
{state.get("weather_alert")}

Transport warnings:
{state.get("transport_warnings")}

Return exactly this JSON schema:
{{
  "budget_explanation": "short explanation",
  "tradeoffs": ["tradeoff1", "tradeoff2"],
  "replanning_suggestions": ["suggestion1", "suggestion2"]
}}
"""

    llm_result = llm_json(prompt)

    if isinstance(llm_result, dict):
        if llm_result.get("budget_explanation"):
            state["budget_explanation"] = llm_result.get("budget_explanation")
        else:
            state["budget_explanation"] = build_budget_explanation(state)

        if llm_result.get("tradeoffs"):
            state["tradeoffs"] = llm_result.get("tradeoffs")

        if llm_result.get("replanning_suggestions"):
            state["replanning_suggestions"] = llm_result.get("replanning_suggestions")
    else:
        state["budget_explanation"] = build_budget_explanation(state)

    return state


def build_budget_explanation(state):
    budget_status = state.get("budget_status", "")
    budget = state.get("budget")
    duration = state.get("duration")
    travelers = state.get("travelers")
    minimum_recommended_budget = state.get("minimum_recommended_budget", 0)
    budget_gap = state.get("budget_gap", 0)

    if budget_status == "not_feasible":
        return (
            f"The total budget of INR {budget} is not feasible for a {duration}-day trip "
            f"for {travelers} traveler(s). The minimum recommended budget is around "
            f"INR {minimum_recommended_budget}, so the current budget is short by about INR {budget_gap}. "
            "The system should not generate a full itinerary until the user revises the budget, duration, "
            "or activity expectations."
        )

    if budget_status == "feasible_with_constraints":
        return (
            f"The budget of INR {budget} can work for {duration} days and {travelers} traveler(s), "
            "but only with strict constraints on stay, transport, food, and paid activities."
        )

    if budget_status == "feasible":
        return (
            f"The budget of INR {budget} is feasible for {duration} days and {travelers} traveler(s) "
            "based on the current allocation."
        )

    return "Budget allocation has been calculated using the available trip details."