import streamlit as st
from graph.workflow import TRIP_WORKFLOW
from memory.memory_store import load, save
from utils.error_handler import ErrorHandler

st.set_page_config(page_title="Smart Trip Planner", layout="centered")

# ----- Session state ----------
if "trip_state" not in st.session_state:
    st.session_state.trip_state = load()
if "messages" not in st.session_state:
    st.session_state.messages = []

# ----- Helper -----
def append_user(msg: str):
    st.session_state.messages.append({"role": "user", "content": msg})

def append_bot(msg: str):
    st.session_state.messages.append({"role": "assistant", "content": msg})

# ----- UI -----
st.title("🤖 Smart Trip Planning Assistant")

for m in st.session_state.messages:
    if m["role"] == "user":
        st.chat_message("user").write(m["content"])
    else:
        st.chat_message("assistant").write(m["content"])

if prompt := st.chat_input("Ask about your trip…"):
    try:
        append_user(prompt)

        # Update state with the new user query
        st.session_state.trip_state["user_query"] = prompt

        # Run the LangGraph workflow
        result = TRIP_WORKFLOW.invoke(
            st.session_state.trip_state,
            config={"recursion_limit": 50}
        )
        # Workflow returns the final TripState
        st.session_state.trip_state = result

        # Persist state
        save(st.session_state.trip_state)

        # Render final itinerary
        itinerary = st.session_state.trip_state.get("itinerary", {})
        if itinerary:
            bot_msg = "**Your itinerary**\n\n"
            for day, info in itinerary["plan"].items():
                bot_msg += f"**{day}**\n- " + "\n- ".join(info["activities"]) + "\n\n"
            bot_msg += f"**Budget**: {itinerary['budget_summary']['total_estimated_cost']} ({itinerary['budget_summary']['status']})\n\n"
            if itinerary["tradeoffs"]:
                bot_msg += "**Trade‑offs**\n- " + "\n- ".join(itinerary["tradeoffs"]) + "\n\n"
            if itinerary["explanations"]:
                bot_msg += "**Why these choices**\n- " + "\n- ".join(itinerary["explanations"])
        else:
            bot_msg = "Processing…"

        append_bot(bot_msg)
    except Exception as e:
        error_resp = ErrorHandler.generic(e, st.session_state.trip_state)
        append_bot(error_resp["message"])

# Rerun UI
st.experimental_rerun()
