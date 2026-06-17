from tools.tourism_tool import get_attractions


def destination_agent_node(state):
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

    return state