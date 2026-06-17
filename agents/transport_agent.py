from tools.distance_tool import build_transport_plan

def transport_agent_node(state):
    result = build_transport_plan(
        destination=state.get("destination"),
        duration=state.get("duration"),
        activities=state.get("activity_options", []),
        travel_style=state.get("travel_style") or "",
        weather_risks=state.get("weather_risks", []),
        budget_allocation=state.get("budget_allocation")
    )

    state["transport_plan"] = result.get("transport_plan", [])
    state["transport_warnings"] = result.get("transport_warnings", [])

    return state