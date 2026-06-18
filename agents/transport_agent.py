from tools.distance_tool import build_transport_plan


def transport_agent_node(state):
    if state.get("planning_mode") == "destination_discovery":
        state["transport_plan"] = []
        state["transport_warnings"] = [
            "Transport planning is skipped because the user has not selected a destination yet."
        ]
        state["transport_agent_done"] = True

        completed_agents = state.get("completed_agents", [])
        if "transport" not in completed_agents:
            completed_agents.append("transport")
        state["completed_agents"] = completed_agents

        return state

    result = build_transport_plan(
        destination=state.get("destination"),
        duration=state.get("duration"),
        activities=state.get("activity_options", []),
        travel_style=state.get("travel_style") or "",
        weather_risks=state.get("weather_risks", []),
        budget_allocation=state.get("budget_allocation"),
        budget_status=state.get("budget_status", ""),
        weather_alert=state.get("weather_alert", False)
    )

    state["transport_plan"] = result.get("transport_plan", [])
    state["transport_warnings"] = result.get("transport_warnings", [])
    state["transport_agent_done"] = True

    completed_agents = state.get("completed_agents", [])
    if "transport" not in completed_agents:
        completed_agents.append("transport")
    state["completed_agents"] = completed_agents

    return state