def planner_node(state):
    missing = state.get("missing_fields", [])
    needs_replanning = state.get("needs_replanning", False)

    if missing:
        state["route_decision"] = "clarify"
    elif needs_replanning:
        state["route_decision"] = "replan"
    else:
        state["route_decision"] = "plan"

    return state


def planner_route(state):
    return state.get("route_decision", "plan")
