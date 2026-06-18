def get_initial_state():
    return {
        # Latest user message and chat history
        "user_input": "",
        "chat_history": [],

        # Core trip fields
        "destination": None,
        "origin_city": None,
        "dates": None,
        "month": None,
        "duration": None,
        "travelers": None,

        # Budget fields
        "budget": None,
        "budget_type": None,
        "budget_mode": None,
        "per_head_budget": None,

        # Preferences
        "travel_style": None,
        "preferences": [],

        # Planner control fields
        "planning_mode": "",
        "next_agent": "",
        "planner_reason": "",
        "final_ready": False,
        "stop_reason": "",
        "last_processed_user_input": "",
        "weather_replan_done": False,
        "destination_recommendations": [],
        "awaiting_clarification_for": "",

        # Loop control
        "iteration_count": 0,
        "max_iterations": 12,
        "agent_call_history": [],
        "completed_agents": [],
        "agents_to_rerun": [],

        # Change tracking
        "updated_fields": [],
        "missing_fields": [],
        "needs_replanning": False,

        # Destination Agent output
        "suggested_regions": [],
        "activity_options": [],
        "unsuitable_activities": [],
        "destination_agent_done": False,

        # Transport Agent output
        "transport_plan": [],
        "transport_warnings": [],
        "transport_agent_done": False,

        # Weather Agent output
        "weather_info": {},
        "daily_weather": [],
        "weather_risks": [],
        "weather_alert": False,
        "weather_alerts": [],
        "weather_agent_done": False,

        # Budget Agent output
        "budget_allocation": {},
        "budget_status": "",
        "budget_feasible": False,
        "budget_issues": [],
        "minimum_recommended_budget": 0,
        "budget_gap": 0,
        "budget_action": "",
        "replanning_required": False,
        "replanning_suggestions": [],
        "budget_explanation": "",
        "tradeoffs": [],
        "budget_agent_done": False,

        # Validator output
        "validation_status": "",
        "validation_issues": [],
        "validator_done": False,

        # Final output
        "final_itinerary": "",
        "final_response": "",
        "clarification_question": "",
        "itinerary_agent_done": False,

        # Error/debug fields
        "llm_extraction_error": "",
        "data_quality_issues": []
    }


def append_message(state, role, content):
    history = state.get("chat_history", [])

    history.append({
        "role": role,
        "content": content
    })

    state["chat_history"] = history
    return state


def reset_agent_outputs_for_new_plan(state):
    state["suggested_regions"] = []
    state["activity_options"] = []
    state["unsuitable_activities"] = []
    state["destination_agent_done"] = False
    state["destination_recommendations"] = []
    

    state["transport_plan"] = []
    state["transport_warnings"] = []
    state["transport_agent_done"] = False

    state["weather_info"] = {}
    state["daily_weather"] = []
    state["weather_risks"] = []
    state["weather_alert"] = False
    state["weather_alerts"] = []
    state["weather_agent_done"] = False

    state["budget_allocation"] = {}
    state["budget_status"] = ""
    state["budget_feasible"] = False
    state["budget_issues"] = []
    state["minimum_recommended_budget"] = 0
    state["budget_gap"] = 0
    state["budget_action"] = ""
    state["replanning_required"] = False
    state["replanning_suggestions"] = []
    state["budget_explanation"] = ""
    state["tradeoffs"] = []
    state["budget_agent_done"] = False

    state["validation_status"] = ""
    state["validation_issues"] = []
    state["validator_done"] = False

    state["final_itinerary"] = ""
    state["final_response"] = ""
    state["clarification_question"] = ""
    state["itinerary_agent_done"] = False

    state["final_ready"] = False
    state["stop_reason"] = ""
    state["next_agent"] = ""
    state["planner_reason"] = ""

    return state