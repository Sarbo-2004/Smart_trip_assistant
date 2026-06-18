def format_money(value):
    try:
        return f"INR {round(float(value), 2):,.2f}"
    except Exception:
        return "N/A"


def format_list(items):
    if not items:
        return "- None"
    return "\n".join(f"- {item}" for item in items)


def format_budget_summary(state):
    budget_status = state.get("budget_status", "")
    budget = state.get("budget")
    minimum_budget = state.get("minimum_recommended_budget", 0)
    budget_gap = state.get("budget_gap", 0)

    if budget_status == "not_feasible":
        return (
            f"- Budget Status: Not feasible\n"
            f"- Current Budget: {format_money(budget)}\n"
            f"- Minimum Recommended Budget: {format_money(minimum_budget)}\n"
            f"- Budget Gap: {format_money(budget_gap)}"
        )

    if budget_status == "estimated_minimum":
        return (
            f"- Budget Status: Estimated minimum\n"
            f"- Estimated Minimum Budget: {format_money(minimum_budget)}\n"
            "- Planning Note: This is the lowest workable estimate using budget assumptions."
        )

    if budget_status == "feasible_with_constraints":
        return (
            f"- Budget Status: Feasible with constraints\n"
            f"- Current Budget: {format_money(budget)}\n"
            "- Planning Note: The trip can continue, but expenses must be controlled carefully."
        )

    if budget_status == "feasible":
        return (
            f"- Budget Status: Feasible\n"
            f"- Current Budget: {format_money(budget)}\n"
            "- Planning Note: The trip can continue within the given budget."
        )

    return "- Budget status is not available."


def format_budget_failure_response(state):
    destination = state.get("destination")
    duration = state.get("duration")
    travelers = state.get("travelers")
    budget = state.get("budget")
    minimum_budget = state.get("minimum_recommended_budget", 0)
    budget_gap = state.get("budget_gap", 0)
    budget_issues = state.get("budget_issues", [])
    replanning_suggestions = state.get("replanning_suggestions", [])
    budget_explanation = state.get("budget_explanation", "")

    response = f"""
# Budget Feasibility Check Failed

A full itinerary has not been generated because the current budget is not feasible.

## Trip Request

- Destination: {destination}
- Duration: {duration} days
- Travelers: {travelers}
- Current Budget: {format_money(budget)}

## Budget Result

- Minimum Recommended Budget: {format_money(minimum_budget)}
- Budget Gap: {format_money(budget_gap)}

## Why Planning Stopped

{budget_explanation if budget_explanation else format_list(budget_issues)}

## Suggested Fixes

{format_list(replanning_suggestions)}

## What You Can Reply

- Increase the total budget to around {format_money(minimum_budget)}
- Reduce the trip duration
- Make it a strict budget trip
- Keep only one city or nearby region
- Remove paid activities
"""

    return response.strip()


def format_destination_discovery_response(state):
    budget = state.get("budget")
    duration = state.get("duration")
    travelers = state.get("travelers")
    recommendations = state.get("destination_recommendations", [])
    tradeoffs = state.get("tradeoffs", [])
    origin_city = state.get("origin_city")
    month = state.get("month") or state.get("dates")

    if not recommendations:
        return (
            "# Destination Recommendation Incomplete\n\n"
            "I could not generate destination recommendations from the current details.\n\n"
            "Please share your starting city and preferred trip type, for example:\n\n"
            "- Starting city: Greater Noida\n"
            "- Trip type: heritage, hill station, spiritual, relaxed, beach, adventure, or budget\n"
        )

    lines = [
        "# Budget-Based Destination Recommendations",
        "",
        f"You asked where you can go with a budget of {format_money(budget)} for {travelers} traveler(s) and {duration} day(s).",
        "",
        f"- Travel Time: {month if month else 'Not specified'}",
        f"- Origin City: {origin_city if origin_city else 'Not specified'}",
        "",
        "## Budget Feasibility",
        "",
        format_budget_summary(state),
        "",
        "## Recommended Destination Options",
        ""
    ]

    for index, item in enumerate(recommendations, start=1):
        lines.append(f"### {index}. {item.get('destination')}")
        lines.append(f"- Why it fits: {item.get('why_suitable')}")
        lines.append(f"- Trip type: {item.get('recommended_trip_type')}")
        lines.append(f"- Budget fit: {item.get('budget_fit')}")

        constraints = item.get("estimated_constraints", [])
        if constraints:
            lines.append("- Constraints:")
            for constraint in constraints:
                lines.append(f"  - {constraint}")

        if item.get("recommended_duration"):
            lines.append(f"- Recommended duration: {item.get('recommended_duration')}")

        if item.get("travel_advice"):
            lines.append(f"- Travel advice: {item.get('travel_advice')}")

        lines.append("")

    lines.extend([
        "## Important Trade-offs",
        "",
        format_list(tradeoffs),
        "",
        "## Next Step",
        ""
    ])

    if not origin_city:
        lines.append("Please share your starting city so I can refine the recommendations based on travel cost.")
    else:
        lines.append("Choose one destination option, and I can create a full day-wise itinerary for it.")

    return "\n".join(lines).strip()


def format_weather_alert_summary(state):
    weather_alert = state.get("weather_alert", False)
    weather_alerts = state.get("weather_alerts", [])

    if not weather_alert:
        return "- No major OpenWeather alert was detected."

    lines = []

    for alert in weather_alerts:
        day = alert.get("day")
        city = alert.get("city")
        risks = alert.get("risks", [])
        avoid = alert.get("avoid", [])
        recommend = alert.get("recommend", [])

        lines.append(f"- Day {day}, {city}: {', '.join(risks) if risks else 'Weather risk detected'}")

        if avoid:
            lines.append(f"  - Avoid: {', '.join(avoid)}")

        if recommend:
            lines.append(f"  - Adjustment: {', '.join(recommend)}")

    return "\n".join(lines)


def format_concise_itinerary(state):
    transport_plan = state.get("transport_plan", [])
    weather_alerts = state.get("weather_alerts", [])

    if not transport_plan:
        return "No day-wise itinerary is available."

    alert_by_day = {
        alert.get("day"): alert
        for alert in weather_alerts
        if alert.get("day") is not None
    }

    lines = []

    for item in transport_plan:
        day = item.get("day")
        region = item.get("region", "Flexible area")
        places = item.get("places_order", [])
        note = item.get("travel_note", "")

        if not isinstance(places, list):
            places = [str(places)]

        morning = places[0:2]
        afternoon = places[2:3]
        evening = places[3:4]

        alert = alert_by_day.get(day)
        has_weather_alert = alert is not None

        lines.append(f"## Day {day}: {region}")

        if has_weather_alert:
            lines.append("- Weather-aware plan: Outdoor-heavy activities are kept for morning/evening.")

        if morning:
            lines.append(f"- Morning: {' -> '.join(morning)}")
        else:
            lines.append("- Morning: Start with a nearby low-movement activity.")

        if has_weather_alert:
            lines.append("- Afternoon: Keep this slot light. Prefer indoor/rest/cafe/museum time because of weather risk.")
        elif afternoon:
            lines.append(f"- Afternoon: {' -> '.join(afternoon)}")
        else:
            lines.append("- Afternoon: Lunch and rest buffer.")

        if evening:
            lines.append(f"- Evening: {' -> '.join(evening)}")
        else:
            lines.append("- Evening: Local market, food street, or relaxed nearby exploration.")

        if note:
            lines.append(f"- Logistics: {note}")

        if has_weather_alert:
            avoid = alert.get("avoid", [])
            recommend = alert.get("recommend", [])

            if avoid:
                lines.append(f"- Avoid: {', '.join(avoid)}")

            if recommend:
                lines.append(f"- Adjustment: {', '.join(recommend)}")

        lines.append("")

    return "\n".join(lines)


def format_tradeoffs(state):
    tradeoffs = state.get("tradeoffs", [])

    if not tradeoffs:
        return "- No major trade-offs required."

    cleaned = []

    for item in tradeoffs:
        text = str(item).strip()
        if text and text not in cleaned:
            cleaned.append(text)

    return "\n".join(f"- {item}" for item in cleaned[:6])


def itinerary_agent_node(state):
    if state.get("planning_mode") == "fixed_destination" and not state.get("destination"):
        response = "I still need the destination before I can create a trip itinerary."

        state["final_response"] = response
        state["final_itinerary"] = response
        state["itinerary_agent_done"] = True
        state["final_ready"] = False

        return state

    if not state.get("budget_status") or not state.get("budget_allocation"):
        response = (
            "# Budget Check Incomplete\n\n"
            "I cannot generate the final itinerary yet because the Budget Agent output is missing or incomplete.\n\n"
            "Please check these fields in the sidebar:\n"
            "- `budget_status`\n"
            "- `budget_allocation`\n"
            "- `budget_agent_done`\n\n"
            "The Planner should route back to the Budget Agent before creating the itinerary."
        )

        state["final_response"] = response
        state["final_itinerary"] = response
        state["itinerary_agent_done"] = True
        state["final_ready"] = False

        return state

    if (
        state.get("budget_action") == "stop_and_ask_user"
        or state.get("budget_status") == "not_feasible"
    ):
        response = format_budget_failure_response(state)

        state["final_response"] = response
        state["final_itinerary"] = response
        state["itinerary_agent_done"] = True
        state["final_ready"] = True

        completed_agents = state.get("completed_agents", [])
        if "itinerary" not in completed_agents:
            completed_agents.append("itinerary")
        state["completed_agents"] = completed_agents

        return state

    if state.get("planning_mode") == "destination_discovery":
        response = format_destination_discovery_response(state)

        state["final_response"] = response
        state["final_itinerary"] = response
        state["itinerary_agent_done"] = True
        state["final_ready"] = True

        completed_agents = state.get("completed_agents", [])
        if "itinerary" not in completed_agents:
            completed_agents.append("itinerary")
        state["completed_agents"] = completed_agents

        return state

    destination = state.get("destination")
    duration = state.get("duration")
    travelers = state.get("travelers")

    response = f"""
# Trip Summary

A {duration}-day trip to {str(destination).title()} has been planned for {travelers} traveler(s).

---

# Budget Feasibility

{format_budget_summary(state)}

---

# Weather Alert Handling

{format_weather_alert_summary(state)}

---

# Day-wise Itinerary

{format_concise_itinerary(state)}

---

# Key Trade-offs

{format_tradeoffs(state)}

---

# Next Step

If you want, you can ask me to:
- make the trip cheaper
- reduce travel movement
- add more indoor options
- make it more relaxed
- increase or decrease the number of travelers
"""

    state["final_response"] = response.strip()
    state["final_itinerary"] = response.strip()
    state["itinerary_agent_done"] = True
    state["final_ready"] = True

    completed_agents = state.get("completed_agents", [])
    if "itinerary" not in completed_agents:
        completed_agents.append("itinerary")
    state["completed_agents"] = completed_agents

    return state