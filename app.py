import streamlit as st
from graph.workflow import TRIP_WORKFLOW
from memory.memory_store import get_initial_state, append_message
from utils.error_handler import safe_error_message


APP_STATE_VERSION = "clean_chat_v3"


st.set_page_config(
    page_title="Smart Trip Planning Assistant",
    page_icon="🧭",
    layout="wide"
)


if st.session_state.get("app_state_version") != APP_STATE_VERSION:
    st.session_state.clear()
    st.session_state.app_state_version = APP_STATE_VERSION


NODE_DISPLAY_NAMES = {
    "input_processor": "Input Processor",
    "planner": "Planner Agent",
    "clarification": "Clarification Node",
    "replanner": "Replanner Node",
    "destination": "Destination Agent",
    "transport": "Transport Agent",
    "weather": "Weather Agent",
    "budget": "Budget Agent",
    "validator": "Validator Node",
    "itinerary": "Itinerary Agent"
}


NODE_OUTPUT_KEYS = {
    "input_processor": [
        "destination",
        "dates",
        "month",
        "duration",
        "budget",
        "budget_type",
        "per_head_budget",
        "travelers",
        "travel_style",
        "preferences",
        "updated_fields",
        "missing_fields"
    ],
    "planner": [
        "route_decision",
        "needs_replanning",
        "affected_agents"
    ],
    "clarification": [
        "clarification_question",
        "missing_fields"
    ],
    "replanner": [
        "replan_route",
        "affected_agents",
        "updated_fields"
    ],
    "destination": [
        "suggested_regions",
        "activity_options",
        "unsuitable_activities"
    ],
    "transport": [
        "transport_plan",
        "transport_warnings"
    ],
    "weather": [
        "weather_info",
        "daily_weather",
        "weather_risks",
        "weather_alert",
        "weather_alerts"
    ],
    "budget": [
        "budget_status",
        "budget_allocation",
        "budget_explanation",
        "tradeoffs"
    ],
    "validator": [
        "validation_status",
        "validation_issues"
    ],
    "itinerary": [
        "final_response"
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
        "Input Processor": {
            "destination": result.get("destination"),
            "dates": result.get("dates"),
            "month": result.get("month"),
            "duration": result.get("duration"),
            "budget": result.get("budget"),
            "budget_type": result.get("budget_type"),
            "per_head_budget": result.get("per_head_budget"),
            "travelers": result.get("travelers"),
            "travel_style": result.get("travel_style"),
            "preferences": result.get("preferences"),
            "updated_fields": result.get("updated_fields"),
            "missing_fields": result.get("missing_fields")
        },
        "Planner Agent": {
            "route_decision": result.get("route_decision"),
            "needs_replanning": result.get("needs_replanning"),
            "affected_agents": result.get("affected_agents")
        },
        "Replanner Node": {
            "replan_route": result.get("replan_route"),
            "affected_agents": result.get("affected_agents"),
            "updated_fields": result.get("updated_fields")
        },
        "Destination Agent": {
            "suggested_regions": result.get("suggested_regions"),
            "activity_options": result.get("activity_options"),
            "unsuitable_activities": result.get("unsuitable_activities")
        },
        "Transport Agent": {
            "transport_plan": result.get("transport_plan"),
            "transport_warnings": result.get("transport_warnings")
        },
        "Weather Agent": {
            "weather_info": result.get("weather_info"),
            "daily_weather": result.get("daily_weather"),
            "weather_risks": result.get("weather_risks"),
            "weather_alert": result.get("weather_alert"),
            "weather_alerts": result.get("weather_alerts")
        },
        "Budget Agent": {
            "budget_status": result.get("budget_status"),
            "budget_allocation": result.get("budget_allocation"),
            "budget_explanation": result.get("budget_explanation"),
            "tradeoffs": result.get("tradeoffs")
        },
        "Validator Node": {
            "validation_status": result.get("validation_status"),
            "validation_issues": result.get("validation_issues")
        },
        "Itinerary Agent": {
            "final_response": result.get("final_response")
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
st.caption("LangGraph + Gemini + OpenWeather API + Shared TripState")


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

        state = append_message(state, "user", user_input)

        with st.spinner("Planning your trip..."):
            result, agent_events = run_graph_silently(state)

        if result.get("clarification_question"):
            assistant_response = result["clarification_question"]
        else:
            assistant_response = result.get(
                "final_response",
                "I could not generate a plan. Please try again."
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
        "destination": st.session_state.trip_state.get("destination"),
        "dates": st.session_state.trip_state.get("dates"),
        "month": st.session_state.trip_state.get("month"),
        "duration": st.session_state.trip_state.get("duration"),
        "budget": st.session_state.trip_state.get("budget"),
        "budget_type": st.session_state.trip_state.get("budget_type"),
        "per_head_budget": st.session_state.trip_state.get("per_head_budget"),
        "travelers": st.session_state.trip_state.get("travelers"),
        "travel_style": st.session_state.trip_state.get("travel_style"),
        "updated_fields": st.session_state.trip_state.get("updated_fields"),
        "missing_fields": st.session_state.trip_state.get("missing_fields"),
        "route_decision": st.session_state.trip_state.get("route_decision"),
        "replan_route": st.session_state.trip_state.get("replan_route"),
        "affected_agents": st.session_state.trip_state.get("affected_agents"),
        "weather_alert": st.session_state.trip_state.get("weather_alert"),
        "budget_status": st.session_state.trip_state.get("budget_status"),
        "validation_status": st.session_state.trip_state.get("validation_status")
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
