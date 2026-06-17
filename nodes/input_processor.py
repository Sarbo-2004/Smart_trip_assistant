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

    destination = normalize_title(data.get("destination"))
    if destination:
        normalized["destination"] = destination

    dates = normalize_text(data.get("dates"))
    if dates:
        normalized["dates"] = dates

    month = normalize_title(data.get("month"))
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


def input_processor_node(state):
    user_input = state.get("user_input", "")
    previous_state = dict(state)

    prompt = f"""
Return only valid JSON.

You are an Input Processor for a smart trip planning assistant.

Extract structured trip planning fields from the latest user message.

Latest user message:
{user_input}

Existing TripState:
{{
  "destination": {repr(state.get("destination"))},
  "dates": {repr(state.get("dates"))},
  "month": {repr(state.get("month"))},
  "duration": {repr(state.get("duration"))},
  "budget": {repr(state.get("budget"))},
  "budget_type": {repr(state.get("budget_type"))},
  "per_head_budget": {repr(state.get("per_head_budget"))},
  "travelers": {repr(state.get("travelers"))},
  "travel_style": {repr(state.get("travel_style"))},
  "preferences": {repr(state.get("preferences", []))}
}}

Rules:
- Understand flexible natural language.
- From "Plan a 3-day Jaisalmer trip in May for 2 people with budget 30000", extract:
  destination = "Jaisalmer"
  month = "May"
  duration = 3
  travelers = 2
  budget = 30000
  budget_type = "total"
- If user says "10000 per head", "10k each", or "per person budget", set budget_type = "per_head" and per_head_budget.
- If travelers are known and budget_type is "per_head", calculate total budget.
- Extract preferences such as desert safari, forts, outdoor sightseeing, markets, beaches, nightlife, museums, adventure, food, water sports.
- Do not overwrite existing fields with null.

Return exactly this JSON schema:
{{
  "destination": null or string,
  "dates": null or string,
  "month": null or string,
  "duration": null or integer,
  "budget": null or number,
  "budget_type": null or "total" or "per_head",
  "per_head_budget": null or number,
  "travelers": null or integer,
  "travel_style": null or string,
  "preferences": []
}}
"""

    extracted_raw = llm_json(prompt)

    if extracted_raw.get("_llm_error"):
        state["llm_extraction_error"] = extracted_raw.get("_llm_error")
        state["updated_fields"] = []
        state["missing_fields"] = ["llm_extraction_failed"]
        state["needs_replanning"] = False
        return state

    extracted = normalize_extracted_data(extracted_raw)

    if extracted.get("budget_type") == "per_head":
        per_head_budget = extracted.get("per_head_budget") or state.get("per_head_budget")
        travelers = extracted.get("travelers") or state.get("travelers")

        if per_head_budget and travelers:
            extracted["budget"] = per_head_budget * travelers

    updated_fields = []

    for key in [
        "destination",
        "dates",
        "month",
        "duration",
        "budget",
        "budget_type",
        "per_head_budget",
        "travelers",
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

    missing_fields = []

    if not state.get("destination"):
        missing_fields.append("destination")

    if not state.get("month") and not state.get("dates"):
        missing_fields.append("travel_time")

    if not state.get("duration"):
        missing_fields.append("duration")

    if not state.get("travelers"):
        missing_fields.append("travelers")

    if not state.get("budget"):
        if state.get("budget_type") == "per_head" and state.get("per_head_budget") and not state.get("travelers"):
            missing_fields.append("travelers")
        else:
            missing_fields.append("budget")

    state["llm_extraction_error"] = ""
    state["updated_fields"] = list(dict.fromkeys(updated_fields))
    state["missing_fields"] = list(dict.fromkeys(missing_fields))
    state["needs_replanning"] = bool(state["updated_fields"] and state.get("final_itinerary"))

    return state


