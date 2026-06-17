def replanner_node(state):
    updated = set(state.get("updated_fields", []))

    if "destination" in updated or "preferences" in updated or "travel_style" in updated:
        state["affected_agents"] = [
            "destination",
            "transport",
            "weather",
            "budget",
            "validator",
            "itinerary"
        ]
        state["replan_route"] = "destination"

    elif "duration" in updated or "travelers" in updated:
        state["affected_agents"] = [
            "transport",
            "weather",
            "budget",
            "validator",
            "itinerary"
        ]
        state["replan_route"] = "transport"

    elif "month" in updated or "dates" in updated:
        state["affected_agents"] = [
            "weather",
            "budget",
            "validator",
            "itinerary"
        ]
        state["replan_route"] = "weather"

    elif "budget" in updated or "per_head_budget" in updated or "budget_type" in updated:
        state["affected_agents"] = [
            "budget",
            "validator",
            "itinerary"
        ]
        state["replan_route"] = "budget"

    else:
        state["affected_agents"] = ["itinerary"]
        state["replan_route"] = "itinerary"

    return state


def replan_route(state):
    return state.get("replan_route", "itinerary")