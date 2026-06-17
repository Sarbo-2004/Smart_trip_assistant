def get_initial_state():
    return {
        "_fields": [],        "chat_history": [],
        "missing_fields": [],
        "needs_replanning": False,
        "route_decision": "",
        "replan_route": "",
        "affected_agents": [],

        "destination": None,
        "dates": None,
        "month": None,
        "duration": None,
        "budget": None,
        "budget_type": None,
        "per_head_budget": None,
        "travelers": None,
        "travel_style": None,

        "suggested_regions": [],
        "activity_options": [],
        "unsuitable_activities": [],

        "transport_plan": [],
        "transport_warnings": [],

        "weather_info": {},
        "daily_weather": [],
        "weather_risks": [],
        "weather_alert": False,
        "weather_alerts": [],

        "budget_allocation": {},
        "budget_status": "",
        "budget_explanation": "",
        "tradeoffs": [],
        "budget_feasible": False,
        "budget_issues": [],

        "validation_status": "",
        "validation_issues": [],

        "final_itinerary": "",
        "final_response": "",
        "clarification_question": ""
    }


def append_message(state, role, content):
    history = state.get("chat_history", [])
    history.append({"role": role, "content": content})
    state["chat_history"] = history
    return state
