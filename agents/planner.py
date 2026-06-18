from services.llm import llm_json


NULL_VALUES = [None, "", "null", "None", "NONE"]


def is_present(value):
    return value not in NULL_VALUES


def normalize_text(value):
    if not is_present(value):
        return None
    return str(value).strip()


def normalize_title(value):
    text = normalize_text(value)
    if not text:
        return None
    return text.title()


def normalize_int(value):
    if not is_present(value):
        return None

    if isinstance(value, int):
        return value

    if isinstance(value, float):
        return int(value)

    text = str(value).lower().replace(",", "").strip()

    if text.endswith("k"):
        try:
            return int(float(text[:-1]) * 1000)
        except Exception:
            return None

    cleaned = ""

    for char in text:
        if char.isdigit() or char == ".":
            cleaned += char

    if not cleaned:
        return None

    try:
        return int(float(cleaned))
    except Exception:
        return None


def normalize_month_from_text(value):
    text = normalize_text(value)

    if not text:
        return None

    month_map = {
        "jan": "January",
        "january": "January",
        "feb": "February",
        "february": "February",
        "mar": "March",
        "march": "March",
        "apr": "April",
        "april": "April",
        "may": "May",
        "jun": "June",
        "june": "June",
        "jul": "July",
        "july": "July",
        "aug": "August",
        "august": "August",
        "sep": "September",
        "sept": "September",
        "september": "September",
        "oct": "October",
        "october": "October",
        "nov": "November",
        "november": "November",
        "dec": "December",
        "december": "December"
    }

    return month_map.get(text.lower().strip(), text.title())


def normalize_budget_type(value):
    if not is_present(value):
        return None

    text = str(value).lower().strip()

    if text in ["total", "overall", "full", "complete"]:
        return "total"

    if text in [
        "per_head",
        "per head",
        "per person",
        "per_person",
        "each",
        "per traveller",
        "per traveler"
    ]:
        return "per_head"

    return None


def normalize_budget_mode(value):
    if not is_present(value):
        return None

    text = str(value).lower().strip()

    if text in [
        "minimum_possible",
        "minimum",
        "least",
        "lowest",
        "cheapest",
        "budget_estimate",
        "estimate_minimum"
    ]:
        return "minimum_possible"

    if text in ["fixed", "given", "user_given"]:
        return "fixed"

    return None


def normalize_planning_mode(value):
    if not is_present(value):
        return None

    text = str(value).lower().strip()

    if text in [
        "destination_discovery",
        "recommend_destination",
        "where_can_i_go",
        "budget_based_destination"
    ]:
        return "destination_discovery"

    if text in [
        "fixed_destination",
        "known_destination",
        "itinerary_planning"
    ]:
        return "fixed_destination"

    return None


def normalize_preferences(value):
    if not isinstance(value, list):
        return []

    preferences = []

    for item in value:
        text = normalize_text(item)
        if text:
            preferences.append(text)

    return preferences


def normalize_extracted_data(data):
    if not isinstance(data, dict):
        return {}

    normalized = {}

    planning_mode = normalize_planning_mode(data.get("planning_mode"))
    if planning_mode:
        normalized["planning_mode"] = planning_mode

    destination = normalize_title(data.get("destination"))
    if destination:
        normalized["destination"] = destination

    origin_city = normalize_title(data.get("origin_city"))
    if origin_city:
        normalized["origin_city"] = origin_city

    dates = normalize_text(data.get("dates"))
    if dates:
        normalized["dates"] = dates

    month = normalize_month_from_text(data.get("month"))
    if month:
        normalized["month"] = month

    duration = normalize_int(data.get("duration"))
    if duration:
        normalized["duration"] = duration

    travelers = normalize_int(data.get("travelers"))
    if travelers:
        normalized["travelers"] = travelers

    budget = normalize_int(data.get("budget"))
    if budget:
        normalized["budget"] = budget

    budget_type = normalize_budget_type(data.get("budget_type"))
    if budget_type:
        normalized["budget_type"] = budget_type

    budget_mode = normalize_budget_mode(data.get("budget_mode"))
    if budget_mode:
        normalized["budget_mode"] = budget_mode

    per_head_budget = normalize_int(data.get("per_head_budget"))
    if per_head_budget:
        normalized["per_head_budget"] = per_head_budget

    travel_style = normalize_text(data.get("travel_style"))
    if travel_style:
        normalized["travel_style"] = travel_style

    preferences = normalize_preferences(data.get("preferences"))
    if preferences:
        normalized["preferences"] = preferences

    return normalized


def clear_final_outputs(state):
    state["final_response"] = ""
    state["final_itinerary"] = ""
    state["itinerary_agent_done"] = False
    state["final_ready"] = False
    return state


def reset_destination_outputs(state):
    state["suggested_regions"] = []
    state["activity_options"] = []
    state["unsuitable_activities"] = []
    state["destination_recommendations"] = []
    state["destination_agent_done"] = False
    return state


def reset_transport_outputs(state):
    state["transport_plan"] = []
    state["transport_warnings"] = []
    state["transport_agent_done"] = False
    return state


def reset_weather_outputs(state):
    state["weather_info"] = {}
    state["daily_weather"] = []
    state["weather_risks"] = []
    state["weather_alert"] = False
    state["weather_alerts"] = []
    state["weather_agent_done"] = False
    state["weather_replan_done"] = False
    return state


def reset_budget_outputs(state):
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
    return state


def reset_validator_outputs(state):
    state["validation_status"] = ""
    state["validation_issues"] = []
    state["validator_done"] = False
    return state


def reset_downstream_outputs(state, updated_fields):
    updated = set(updated_fields)

    if "destination" in updated or "preferences" in updated or "travel_style" in updated:
        reset_destination_outputs(state)
        reset_transport_outputs(state)
        reset_weather_outputs(state)
        reset_budget_outputs(state)
        reset_validator_outputs(state)
        clear_final_outputs(state)

    elif "duration" in updated or "travelers" in updated:
        reset_transport_outputs(state)
        reset_weather_outputs(state)
        reset_budget_outputs(state)
        reset_validator_outputs(state)
        clear_final_outputs(state)

    elif "month" in updated or "dates" in updated:
        reset_weather_outputs(state)
        reset_budget_outputs(state)
        reset_validator_outputs(state)
        clear_final_outputs(state)

    elif "budget" in updated or "budget_type" in updated or "per_head_budget" in updated or "budget_mode" in updated:
        reset_budget_outputs(state)
        reset_validator_outputs(state)
        clear_final_outputs(state)

    elif "origin_city" in updated:
        reset_destination_outputs(state)
        clear_final_outputs(state)

    return state


def handle_pending_clarification_answer(state):
    awaiting_field = state.get("awaiting_clarification_for")
    user_input = state.get("user_input", "")

    if not awaiting_field or not user_input:
        return state, False

    if awaiting_field == "llm_extraction_failed":
        state["awaiting_clarification_for"] = ""
        return state, False

    value = normalize_text(user_input)

    if not value:
        return state, False

    updated_fields = []

    if awaiting_field == "travel_time":
        month_value = normalize_month_from_text(value)

        if month_value:
            state["month"] = month_value
            updated_fields.append("month")
            reset_weather_outputs(state)
            reset_budget_outputs(state)
            reset_validator_outputs(state)
            clear_final_outputs(state)

    elif awaiting_field == "origin_city":
        state["origin_city"] = normalize_title(value)
        updated_fields.append("origin_city")
        reset_destination_outputs(state)
        clear_final_outputs(state)

    elif awaiting_field == "destination":
        state["destination"] = normalize_title(value)
        state["planning_mode"] = "fixed_destination"
        updated_fields.extend(["destination", "planning_mode"])
        reset_destination_outputs(state)
        reset_transport_outputs(state)
        reset_weather_outputs(state)
        reset_budget_outputs(state)
        reset_validator_outputs(state)
        clear_final_outputs(state)

    elif awaiting_field == "duration":
        duration = normalize_int(value)

        if duration:
            state["duration"] = duration
            updated_fields.append("duration")
            reset_transport_outputs(state)
            reset_weather_outputs(state)
            reset_budget_outputs(state)
            reset_validator_outputs(state)
            clear_final_outputs(state)

    elif awaiting_field == "travelers":
        travelers = normalize_int(value)

        if travelers:
            state["travelers"] = travelers
            updated_fields.append("travelers")

            if state.get("budget_type") == "per_head" and state.get("per_head_budget"):
                state["budget"] = int(state["per_head_budget"]) * int(travelers)
                updated_fields.append("budget")

            reset_transport_outputs(state)
            reset_budget_outputs(state)
            reset_validator_outputs(state)
            clear_final_outputs(state)

    elif awaiting_field == "budget":
        budget = normalize_int(value)

        if budget:
            state["budget"] = budget
            state["budget_type"] = "total"
            state["budget_mode"] = "fixed"
            updated_fields.extend(["budget", "budget_type", "budget_mode"])
            reset_budget_outputs(state)
            reset_validator_outputs(state)
            clear_final_outputs(state)

    else:
        return state, False

    state["awaiting_clarification_for"] = ""
    state["clarification_question"] = ""
    state["updated_fields"] = list(dict.fromkeys(updated_fields))
    state["missing_fields"] = []
    state["last_processed_user_input"] = user_input
    state["llm_extraction_error"] = ""

    return state, True


def extract_and_merge_user_message(state):
    user_input = state.get("user_input", "")

    if not user_input:
        return state

    if state.get("last_processed_user_input") == user_input:
        return state

    previous_state = dict(state)

    prompt = f"""
Return only valid JSON.

You are the Planner/Supervisor Agent for a smart trip planning assistant.

Extract structured information from the latest user message and classify the planning mode.

Latest user message:
{user_input}

Existing TripState:
{{
  "planning_mode": {repr(state.get("planning_mode"))},
  "destination": {repr(state.get("destination"))},
  "origin_city": {repr(state.get("origin_city"))},
  "dates": {repr(state.get("dates"))},
  "month": {repr(state.get("month"))},
  "duration": {repr(state.get("duration"))},
  "travelers": {repr(state.get("travelers"))},
  "budget": {repr(state.get("budget"))},
  "budget_type": {repr(state.get("budget_type"))},
  "budget_mode": {repr(state.get("budget_mode"))},
  "per_head_budget": {repr(state.get("per_head_budget"))},
  "travel_style": {repr(state.get("travel_style"))},
  "preferences": {repr(state.get("preferences", []))}
}}

Rules:
- Understand flexible natural language.
- If user gives a destination, set planning_mode = "fixed_destination".
- If user asks "where can I go", "suggest destination", "recommend places", or gives budget/duration/travelers without destination, set planning_mode = "destination_discovery".
- If user asks for "least minimum budget", "minimum budget", "cheapest possible", or "lowest budget", set budget_mode = "minimum_possible".
- If user gives a numeric budget like 30000, set budget_mode = "fixed" and budget_type = "total" unless user says per head.
- If user says "10000 per head", "10k each", or "per person budget", set budget_type = "per_head" and per_head_budget.
- If travelers are known and budget_type is per_head, calculate total budget.
- If user gives a follow-up update, extract only changed fields.
- Do not overwrite existing fields with null.
- Extract preferences such as forts, desert safari, markets, beaches, food, nightlife, water sports, museums, relaxed trip, outdoor sightseeing.

Return exactly this JSON schema:
{{
  "planning_mode": null or "fixed_destination" or "destination_discovery",
  "destination": null or string,
  "origin_city": null or string,
  "dates": null or string,
  "month": null or string,
  "duration": null or integer,
  "travelers": null or integer,
  "budget": null or number,
  "budget_type": null or "total" or "per_head",
  "budget_mode": null or "fixed" or "minimum_possible",
  "per_head_budget": null or number,
  "travel_style": null or string,
  "preferences": []
}}
"""

    extracted_raw = llm_json(prompt)

    if extracted_raw.get("_llm_error"):
        state["llm_extraction_error"] = extracted_raw.get("_llm_error")
        state["missing_fields"] = ["llm_extraction_failed"]
        state["updated_fields"] = []
        state["last_processed_user_input"] = user_input
        return state

    extracted = normalize_extracted_data(extracted_raw)

    if extracted.get("budget_type") == "per_head":
        per_head_budget = extracted.get("per_head_budget") or state.get("per_head_budget")
        travelers = extracted.get("travelers") or state.get("travelers")

        if per_head_budget and travelers:
            extracted["budget"] = int(per_head_budget) * int(travelers)

    updated_fields = []

    for key in [
        "planning_mode",
        "destination",
        "origin_city",
        "dates",
        "month",
        "duration",
        "travelers",
        "budget",
        "budget_type",
        "budget_mode",
        "per_head_budget",
        "travel_style"
    ]:
        value = extracted.get(key)

        if is_present(value):
            if previous_state.get(key) != value:
                updated_fields.append(key)
            state[key] = value

    extracted_preferences = extracted.get("preferences", [])

    if extracted_preferences:
        old_preferences = state.get("preferences", [])
        merged_preferences = list(dict.fromkeys(old_preferences + extracted_preferences))

        if merged_preferences != old_preferences:
            updated_fields.append("preferences")

        state["preferences"] = merged_preferences

    elif "preferences" not in state:
        state["preferences"] = []

    if state.get("budget_type") == "per_head":
        per_head_budget = state.get("per_head_budget")
        travelers = state.get("travelers")

        if per_head_budget and travelers:
            recalculated_budget = int(per_head_budget) * int(travelers)

            if state.get("budget") != recalculated_budget:
                state["budget"] = recalculated_budget
                updated_fields.append("budget")

    if not state.get("planning_mode"):
        if state.get("destination"):
            state["planning_mode"] = "fixed_destination"
        else:
            state["planning_mode"] = "destination_discovery"

    state["updated_fields"] = list(dict.fromkeys(updated_fields))
    state["needs_replanning"] = bool(state["updated_fields"] and state.get("final_response"))
    state["last_processed_user_input"] = user_input
    state["llm_extraction_error"] = ""

    reset_downstream_outputs(state, state["updated_fields"])

    return state


def detect_missing_fields(state):
    missing_fields = []

    if state.get("missing_fields") == ["llm_extraction_failed"]:
        return ["llm_extraction_failed"]

    planning_mode = state.get("planning_mode")

    if planning_mode != "destination_discovery" and not state.get("destination"):
        missing_fields.append("destination")

    if not state.get("month") and not state.get("dates"):
        missing_fields.append("travel_time")

    if not state.get("duration"):
        missing_fields.append("duration")

    if not state.get("travelers"):
        missing_fields.append("travelers")

    if not state.get("budget"):
        if state.get("budget_mode") == "minimum_possible":
            pass
        elif planning_mode == "destination_discovery":
            missing_fields.append("budget")
        elif state.get("budget_type") == "per_head" and state.get("per_head_budget") and not state.get("travelers"):
            missing_fields.append("travelers")
        else:
            missing_fields.append("budget")

    return list(dict.fromkeys(missing_fields))


def has_enough_data_for_final_response(state):
    planning_mode = state.get("planning_mode")

    if planning_mode == "destination_discovery":
        if not state.get("duration"):
            return False
        if not state.get("travelers"):
            return False
        if not state.get("budget") and state.get("budget_mode") != "minimum_possible":
            return False
        if not state.get("month") and not state.get("dates"):
            return False
        return True

    if planning_mode == "fixed_destination":
        if not state.get("destination"):
            return False
        if not state.get("duration"):
            return False
        if not state.get("travelers"):
            return False
        if not state.get("month") and not state.get("dates"):
            return False
        if not state.get("budget") and state.get("budget_mode") != "minimum_possible":
            return False
        return True

    return False


def count_route_calls(state, agent_name):
    history = state.get("agent_call_history", [])
    return history.count(f"route:{agent_name}")

def is_budget_ready(state):
    if not state.get("budget_agent_done"):
        return False

    if not state.get("budget_status"):
        return False

    if not state.get("budget_allocation"):
        return False

    return True

def decide_next_agent(state):
    missing_fields = state.get("missing_fields", [])
    planning_mode = state.get("planning_mode", "fixed_destination")

    # 1. Safety stop to prevent infinite planner loops
    if state.get("iteration_count", 0) >= state.get("max_iterations", 12):
        state["next_agent"] = "itinerary"
        state["planner_reason"] = (
            "Maximum planner iterations reached. Generating best possible response."
        )
        state["stop_reason"] = "max_iterations_reached"
        return state

    # 2. If required details are missing, ask clarification
    if missing_fields:
        state["next_agent"] = "clarification"
        state["planner_reason"] = "Required information is missing."
        return state

    # 3. If Budget Agent says planning should stop, generate budget-failure response
    if state.get("budget_action") == "stop_and_ask_user":
        state["next_agent"] = "itinerary"
        state["planner_reason"] = (
            "Budget Agent decided planning should stop and user should revise constraints."
        )
        return state

    # 4. Destination discovery flow
    # Example: "I have 30000rs. Where can I go with 5 people for 5 days?"
    if planning_mode == "destination_discovery":
        if not has_enough_data_for_final_response(state):
            state["next_agent"] = "clarification"
            state["planner_reason"] = (
                "Destination discovery is missing required information."
            )
            return state

        if not is_budget_ready(state):
            state["next_agent"] = "budget"
            state["planner_reason"] = (
                "User wants destination recommendations based on budget, "
                "so complete budget feasibility must be checked first."
            )
            return state

        if not state.get("destination_recommendations"):
            if count_route_calls(state, "destination") >= 2:
                state["next_agent"] = "clarification"
                state["planner_reason"] = (
                    "Destination Agent failed to generate recommendations after retries."
                )
                state["clarification_question"] = (
                    "I could not generate destination recommendations from the current details. "
                    "Please share your starting city or preferred trip type."
                )
                state["awaiting_clarification_for"] = "origin_city"
                return state

            state["next_agent"] = "destination"
            state["planner_reason"] = (
                "Budget context is available. Destination Agent should suggest feasible destination options."
            )
            return state

        state["next_agent"] = "itinerary"
        state["planner_reason"] = "Destination discovery response is ready."
        state["final_ready"] = True
        return state

    # 5. Fixed destination flow
    # Example: "Plan a 3-day Jaisalmer trip in May for 2 people with budget 30000"

    if not has_enough_data_for_final_response(state):
        state["next_agent"] = "clarification"
        state["planner_reason"] = (
            "Final response blocked because required trip details are incomplete."
        )
        return state

    if not state.get("activity_options"):
        if count_route_calls(state, "destination") >= 2:
            state["next_agent"] = "clarification"
            state["planner_reason"] = (
                "Destination Agent did not produce usable activities after retries."
            )
            state["data_quality_issues"] = [
                "Destination Agent failed to produce activity options."
            ]
            return state

        state["next_agent"] = "destination"
        state["planner_reason"] = (
            "Destination exists but activity options are missing."
        )
        return state

    if not state.get("transport_plan"):
        if count_route_calls(state, "transport") >= 2:
            state["next_agent"] = "clarification"
            state["planner_reason"] = (
                "Transport Agent did not produce usable transport plan after retries."
            )
            state["data_quality_issues"] = [
                "Transport Agent failed to produce transport plan."
            ]
            return state

        state["next_agent"] = "transport"
        state["planner_reason"] = (
            "Activity options exist but day-wise transport plan is missing."
        )
        return state

    if not state.get("daily_weather") and not state.get("weather_info"):
        state["next_agent"] = "weather"
        state["planner_reason"] = (
            "Transport plan exists. Weather must be checked for planned cities."
        )
        return state

    if state.get("weather_alert") and not state.get("weather_replan_done"):
        state["weather_replan_done"] = True
        reset_transport_outputs(state)

        state["next_agent"] = "transport"
        state["planner_reason"] = (
            "Weather alert detected. Transport plan should be adjusted for safer movement."
        )
        return state

    if not is_budget_ready(state):
        state["next_agent"] = "budget"
        state["planner_reason"] = (
            "Budget feasibility has not been checked or budget output is incomplete."
        )
        return state

    if not state.get("validation_status"):
        state["next_agent"] = "validator"
        state["planner_reason"] = (
            "Core planning data is available. Validator should check consistency."
        )
        return state

    state["next_agent"] = "itinerary"
    state["planner_reason"] = (
        "All required planning data is available. Final response can be generated."
    )
    state["final_ready"] = True
    return state


def planner_node(state):
    state["iteration_count"] = int(state.get("iteration_count", 0)) + 1

    history = state.get("agent_call_history", [])
    history.append("planner")
    state["agent_call_history"] = history

    state, handled_pending_answer = handle_pending_clarification_answer(state)

    if not handled_pending_answer:
        state = extract_and_merge_user_message(state)

    state["missing_fields"] = detect_missing_fields(state)

    state = decide_next_agent(state)

    next_agent = state.get("next_agent", "")
    if next_agent:
        state["agent_call_history"].append(f"route:{next_agent}")

    return state


def planner_route(state):
    return state.get("next_agent", "itinerary")