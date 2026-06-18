from services.llm import llm_json
from tools.tourism_tool import get_attractions


def build_destination_recommendations(state):
    prompt = f"""
Return only valid JSON.

You are a Destination Recommendation Agent in a smart trip planning system.

The user has not selected a fixed destination.
Recommend feasible destinations dynamically based on the shared TripState.

Shared TripState:
Budget: {state.get("budget")}
Budget type: {state.get("budget_type")}
Budget mode: {state.get("budget_mode")}
Budget status: {state.get("budget_status")}
Budget feasible: {state.get("budget_feasible")}
Minimum recommended budget: {state.get("minimum_recommended_budget")}
Budget gap: {state.get("budget_gap")}
Duration: {state.get("duration")}
Travelers: {state.get("travelers")}
Origin city: {state.get("origin_city")}
Month: {state.get("month")}
Dates: {state.get("dates")}
Preferences: {state.get("preferences")}
Travel style: {state.get("travel_style")}
Weather risks: {state.get("weather_risks")}
Weather alert: {state.get("weather_alert")}
Tradeoffs: {state.get("tradeoffs")}

Rules:
- Do not return an empty recommendation list.
- Recommend 3 to 5 practical destinations.
- Use reasoning based on budget, duration, travelers, month, origin city, and preferences.
- If origin city is missing, still recommend general feasible destination options, but mention that origin city is needed for accurate travel cost.
- If budget is tight, prefer nearby, one-city, low-movement, budget-friendly trips.
- Avoid expensive multi-city trips when budget is tight.
- Do not invent exact hotel/train prices.
- Keep recommendations practical.

Return exactly this JSON schema:
{{
  "destination_recommendations": [
    {{
      "destination": "destination name",
      "recommended_trip_type": "one-city / nearby circuit / heritage / beach / hill / spiritual / relaxed / adventure / budget",
      "why_suitable": "why this destination fits the user request",
      "budget_fit": "how this fits the user's budget",
      "estimated_constraints": ["constraint1", "constraint2"],
      "recommended_duration": "recommended duration",
      "travel_advice": "short practical advice",
      "weather_city": "city name suitable for weather API"
    }}
  ],
  "clarification_needed": true or false,
  "clarification_question": null or "question to ask user",
  "unsuitable_options": ["option to avoid"]
}}
"""

    result = llm_json(prompt)

    if result.get("_llm_error"):
        state["destination_recommendations"] = []
        state["suggested_regions"] = []
        state["activity_options"] = []
        state["unsuitable_activities"] = []
        state["destination_agent_done"] = False

        data_quality_issues = state.get("data_quality_issues", [])
        data_quality_issues.append(
            "Destination recommendation failed because LLM did not return valid JSON."
        )
        state["data_quality_issues"] = data_quality_issues

        state["clarification_question"] = (
            "I could not generate destination recommendations properly. "
            "Please share your starting city and preferred trip type, for example: heritage, hill station, beach, spiritual, or relaxed budget trip."
        )
        state["awaiting_clarification_for"] = "origin_city"
        state["stop_reason"] = "destination_recommendation_failed"

        return state

    recommendations = result.get("destination_recommendations", [])

    if not isinstance(recommendations, list):
        recommendations = []

    valid_recommendations = []

    for item in recommendations:
        if not isinstance(item, dict):
            continue

        destination = item.get("destination")

        if destination:
            valid_recommendations.append(item)

    state["destination_recommendations"] = valid_recommendations
    state["unsuitable_activities"] = result.get("unsuitable_options", [])

    state["suggested_regions"] = [
        item.get("destination")
        for item in valid_recommendations
        if item.get("destination")
    ]

    state["activity_options"] = [
        {
            "name": item.get("destination"),
            "region": item.get("destination"),
            "weather_city": item.get("weather_city") or item.get("destination"),
            "category": item.get("recommended_trip_type", "destination_recommendation"),
            "suitable_for": item.get("why_suitable", ""),
            "weather_safe": True,
            "budget_fit": item.get("budget_fit", ""),
            "travel_advice": item.get("travel_advice", ""),
            "estimated_constraints": item.get("estimated_constraints", [])
        }
        for item in valid_recommendations
    ]

    if result.get("clarification_needed") and result.get("clarification_question"):
        state["clarification_question"] = result.get("clarification_question")
        state["stop_reason"] = "destination_recommendation_needs_clarification"

        question_text = str(result.get("clarification_question")).lower()

        if (
            "origin" in question_text
            or "starting city" in question_text
            or "start city" in question_text
        ):
            state["awaiting_clarification_for"] = "origin_city"

    if not valid_recommendations:
        data_quality_issues = state.get("data_quality_issues", [])
        data_quality_issues.append(
            "Destination Agent returned no valid destination recommendations."
        )
        state["data_quality_issues"] = data_quality_issues

        state["destination_agent_done"] = False
        state["clarification_question"] = (
            "I could not generate destination recommendations from the current details. "
            "Please share your starting city or preferred trip type."
        )
        state["awaiting_clarification_for"] = "origin_city"
        return state

    state["destination_agent_done"] = True

    completed_agents = state.get("completed_agents", [])
    if "destination" not in completed_agents:
        completed_agents.append("destination")
    state["completed_agents"] = completed_agents

    return state


def destination_agent_node(state):
    planning_mode = state.get("planning_mode", "fixed_destination")

    if planning_mode == "destination_discovery":
        return build_destination_recommendations(state)

    destination = state.get("destination")
    travel_style = state.get("travel_style") or "balanced"
    preferences = state.get("preferences", [])
    weather_risks = state.get("weather_risks", [])

    result = get_attractions(
        destination=destination,
        travel_style=travel_style,
        preferences=preferences,
        weather_risks=weather_risks
    )

    state["suggested_regions"] = result.get("suggested_regions", [])
    state["activity_options"] = result.get("activity_options", [])
    state["unsuitable_activities"] = result.get("unsuitable_activities", [])
    state["destination_agent_done"] = True

    completed_agents = state.get("completed_agents", [])
    if "destination" not in completed_agents:
        completed_agents.append("destination")
    state["completed_agents"] = completed_agents

    return state