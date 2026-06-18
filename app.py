import streamlit as st
from graph.workflow import TRIP_WORKFLOW
from memory.memory_store import get_initial_state, append_message
from utils.error_handler import safe_error_message


APP_STATE_VERSION = "planner_supervisor_v1"


st.set_page_config(
    page_title="Smart Trip Planning Assistant",
    page_icon="🧭",
    layout="wide"
)


if st.session_state.get("app_state_version") != APP_STATE_VERSION:
    st.session_state.clear()
    st.session_state.app_state_version = APP_STATE_VERSION


NODE_DISPLAY_NAMES = {
    "planner": "Planner / Supervisor Agent",
    "clarification": "Clarification Node",
    "destination": "Destination Agent",
    "transport": "Transport Agent",
    "weather": "Weather Agent",
    "budget": "Budget Agent",
    "validator": "Validator Node",
    "itinerary": "Itinerary Agent"
}


NODE_OUTPUT_KEYS = {
    "planner": [
        "planning_mode",
        "next_agent",
        "planner_reason",
        "iteration_count",
        "max_iterations",
        "agent_call_history",
        "completed_agents",
        "updated_fields",
        "missing_fields",
        "final_ready",
        "stop_reason",
        "llm_extraction_error"
    ],
    "clarification": [
        "clarification_question",
        "missing_fields",
        "llm_extraction_error"
    ],
    "destination": [
        "destination",
        "suggested_regions",
        "activity_options",
        "unsuitable_activities",
        "destination_recommendations",
        "destination_agent_done",
        "data_quality_issues"
    ],
    "transport": [
        "transport_plan",
        "transport_warnings",
        "transport_agent_done"
    ],
    "weather": [
        "weather_info",
        "daily_weather",
        "weather_risks",
        "weather_alert",
        "weather_alerts",
        "weather_agent_done"
    ],
    "budget": [
        "budget_status",
        "budget_feasible",
        "budget_issues",
        "budget_action",
        "minimum_recommended_budget",
        "budget_gap",
        "budget_allocation",
        "budget_explanation",
        "tradeoffs",
        "replanning_required",
        "replanning_suggestions",
        "budget_agent_done"
    ],
    "validator": [
        "validation_status",
        "validation_issues",
        "validator_done"
    ],
    "itinerary": [
        "final_response",
        "final_ready",
        "itinerary_agent_done"
    ]
}


def pick_node_output(node_name, node_state):
    keys = NODE_OUTPUT_KEYS.get(node_name, [])
    return {key: node_state.get(key) for key in keys if key in node_state}


def run_graph_silently(initial_state):
    current_state = dict(initial_state)
    agent_events = []

    for chunk in TRIP_WORKFLOW.stream(current_state, stream_mode="updates"):
        for node_name, node_output in chunk.items():
            display_name = NODE_DISPLAY_NAMES.get(node_name, node_name)

            if isinstance(node_output, dict):
                current_state.update(node_output)
                filtered_output = pick_node_output(node_name, current_state)
            else:
                filtered_output = {"output": node_output}

            agent_events.append({
                "node": node_name,
                "name": display_name,
                "status": "completed",
                "output": filtered_output
            })

    return current_state, agent_events


def build_last_agent_outputs(result):
    return {
        "Planner / Supervisor Agent": {
            "planning_mode": result.get("planning_mode"),
            "next_agent": result.get("next_agent"),
            "planner_reason": result.get("planner_reason"),
            "iteration_count": result.get("iteration_count"),
            "max_iterations": result.get("max_iterations"),
            "agent_call_history": result.get("agent_call_history"),
            "completed_agents": result.get("completed_agents"),
            "updated_fields": result.get("updated_fields"),
            "missing_fields": result.get("missing_fields"),
            "final_ready": result.get("final_ready"),
            "stop_reason": result.get("stop_reason"),
            "llm_extraction_error": result.get("llm_extraction_error")
        },
        "Trip Details": {
            "destination": result.get("destination"),
            "origin_city": result.get("origin_city"),
            "dates": result.get("dates"),
            "month": result.get("month"),
            "duration": result.get("duration"),
            "travelers": result.get("travelers"),
            "budget": result.get("budget"),
            "budget_type": result.get("budget_type"),
            "budget_mode": result.get("budget_mode"),
            "per_head_budget": result.get("per_head_budget"),
            "travel_style": result.get("travel_style"),
            "preferences": result.get("preferences")
        },
        "Destination Agent": {
            "suggested_regions": result.get("suggested_regions"),
            "activity_options": result.get("activity_options"),
            "unsuitable_activities": result.get("unsuitable_activities"),
            "destination_recommendations": result.get("destination_recommendations"),
            "destination_agent_done": result.get("destination_agent_done")
        },
        "Transport Agent": {
            "transport_plan": result.get("transport_plan"),
            "transport_warnings": result.get("transport_warnings"),
            "transport_agent_done": result.get("transport_agent_done")
        },
        "Weather Agent": {
            "weather_info": result.get("weather_info"),
            "daily_weather": result.get("daily_weather"),
            "weather_risks": result.get("weather_risks"),
            "weather_alert": result.get("weather_alert"),
            "weather_alerts": result.get("weather_alerts"),
            "weather_agent_done": result.get("weather_agent_done")
        },
        "Budget Agent": {
            "budget_status": result.get("budget_status"),
            "budget_feasible": result.get("budget_feasible"),
            "budget_issues": result.get("budget_issues"),
            "budget_action": result.get("budget_action"),
            "minimum_recommended_budget": result.get("minimum_recommended_budget"),
            "budget_gap": result.get("budget_gap"),
            "budget_allocation": result.get("budget_allocation"),
            "budget_explanation": result.get("budget_explanation"),
            "tradeoffs": result.get("tradeoffs"),
            "replanning_required": result.get("replanning_required"),
            "replanning_suggestions": result.get("replanning_suggestions"),
            "budget_agent_done": result.get("budget_agent_done")
        },
        "Validator Node": {
            "validation_status": result.get("validation_status"),
            "validation_issues": result.get("validation_issues"),
            "validator_done": result.get("validator_done")
        },
        "Itinerary Agent": {
            "final_response": result.get("final_response"),
            "final_ready": result.get("final_ready"),
            "itinerary_agent_done": result.get("itinerary_agent_done")
        }
    }


def reset_all_state():
    st.session_state.clear()
    st.session_state.app_state_version = APP_STATE_VERSION
    st.session_state.trip_state = get_initial_state()
    st.session_state.messages = []
    st.session_state.last_agent_outputs = {}
    st.session_state.agent_events = []


st.title("🧭 Multi-Agent Smart Trip Planning Assistant")
st.caption("Dynamic Planner/Supervisor + Gemini + OpenWeather API + Shared TripState")


if "trip_state" not in st.session_state:
    st.session_state.trip_state = get_initial_state()

if "messages" not in st.session_state:
    st.session_state.messages = []

if "last_agent_outputs" not in st.session_state:
    st.session_state.last_agent_outputs = {}

if "agent_events" not in st.session_state:
    st.session_state.agent_events = []


for message in st.session_state.messages:
    role = message.get("role")
    content = message.get("content")

    if role in ["user", "assistant"] and isinstance(content, str) and content.strip():
        with st.chat_message(role):
            st.markdown(content)


user_input = st.chat_input("Ask me to plan a trip...")


if user_input:
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    try:
        state = st.session_state.trip_state

        state["user_input"] = user_input
        state["clarification_question"] = ""
        state["final_response"] = ""
        state["final_itinerary"] = ""

        # Reset loop-control fields for each new user turn.
        state["iteration_count"] = 0
        state["next_agent"] = ""
        state["planner_reason"] = ""
        state["final_ready"] = False
        state["stop_reason"] = ""
        state["agent_call_history"] = []

        state = append_message(state, "user", user_input)

        with st.spinner("Planning your trip..."):
            result, agent_events = run_graph_silently(state)

        clarification_question = result.get("clarification_question", "")
        final_response = result.get("final_response", "")

        if clarification_question and clarification_question.strip():
            assistant_response = clarification_question

        elif final_response and final_response.strip():
            assistant_response = final_response

        else:
            assistant_response = (
                "I could not generate a response from the current state. "
                "Please check the Planner/Supervisor output in the sidebar, especially "
                "`next_agent`, `planner_reason`, `missing_fields`, and `data_quality_issues`."
            )


        result = append_message(result, "assistant", assistant_response)

        st.session_state.trip_state = result
        st.session_state.agent_events = agent_events
        st.session_state.last_agent_outputs = build_last_agent_outputs(result)

        st.session_state.messages.append({
            "role": "assistant",
            "content": assistant_response
        })

        with st.chat_message("assistant"):
            st.markdown(assistant_response)

    except Exception as e:
        error_msg = safe_error_message(e)

        st.session_state.messages.append({
            "role": "assistant",
            "content": error_msg
        })

        with st.chat_message("assistant"):
            st.error(error_msg)


with st.sidebar:
    st.header("Current TripState")

    visible_state = {
        "planning_mode": st.session_state.trip_state.get("planning_mode"),
        "next_agent": st.session_state.trip_state.get("next_agent"),
        "planner_reason": st.session_state.trip_state.get("planner_reason"),
        "iteration_count": st.session_state.trip_state.get("iteration_count"),
        "destination": st.session_state.trip_state.get("destination"),
        "origin_city": st.session_state.trip_state.get("origin_city"),
        "month": st.session_state.trip_state.get("month"),
        "dates": st.session_state.trip_state.get("dates"),
        "duration": st.session_state.trip_state.get("duration"),
        "travelers": st.session_state.trip_state.get("travelers"),
        "budget": st.session_state.trip_state.get("budget"),
        "budget_type": st.session_state.trip_state.get("budget_type"),
        "budget_mode": st.session_state.trip_state.get("budget_mode"),
        "updated_fields": st.session_state.trip_state.get("updated_fields"),
        "missing_fields": st.session_state.trip_state.get("missing_fields"),
        "weather_alert": st.session_state.trip_state.get("weather_alert"),
        "budget_status": st.session_state.trip_state.get("budget_status"),
        "budget_action": st.session_state.trip_state.get("budget_action"),
        "validation_status": st.session_state.trip_state.get("validation_status"),
        "final_ready": st.session_state.trip_state.get("final_ready"),
        "stop_reason": st.session_state.trip_state.get("stop_reason")
    }

    st.json(visible_state)

    st.divider()

    st.header("Latest Agent Outputs")

    agent_outputs = st.session_state.get("last_agent_outputs", {})

    if not agent_outputs:
        st.info("Run a trip query to see agent outputs.")
    else:
        for agent_name, output in agent_outputs.items():
            with st.expander(agent_name, expanded=False):
                st.json(output)

    st.divider()

    st.header("Execution Timeline")

    events = st.session_state.get("agent_events", [])

    if not events:
        st.info("No execution timeline yet.")
    else:
        for index, event in enumerate(events, start=1):
            st.markdown(f"{index}. ✅ **{event['name']}**")

    st.divider()

    if st.button("Hard Reset Conversation"):
        reset_all_state()
        st.rerun()
