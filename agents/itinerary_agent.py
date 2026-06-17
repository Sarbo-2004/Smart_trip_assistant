def format_money(value):
    try:
        return f"INR {round(float(value), 2):,.2f}"
    except Exception:
        return "N/A"


def format_list(items):
    if not items:
        return "- None"
    return "\n".join(f"- {item}" for item in items)


def format_weather_alerts(weather_alert, weather_alerts):
    if not weather_alert:
        return "- No OpenWeather alert was detected."

    lines = []

    for alert in weather_alerts:
        lines.append(f"- Day {alert.get('day')} / {alert.get('city')}")

        if alert.get("risks"):
            lines.append(f"  - Risks: {', '.join(alert.get('risks'))}")

        if alert.get("avoid"):
            lines.append(f"  - Avoid: {', '.join(alert.get('avoid'))}")

        if alert.get("recommend"):
            lines.append(f"  - Recommended adjustment: {', '.join(alert.get('recommend'))}")

    return "\n".join(lines)


def format_transport_plan(plan, weather_alerts):
    if not plan:
        return "No transport plan available."

    alert_days = {alert.get("day"): alert for alert in weather_alerts or []}
    lines = []

    for item in plan:
        day = item.get("day", "")
        region = item.get("region", "Flexible area")
        weather_city = item.get("weather_city", "")
        places = item.get("places_order", [])
        note = item.get("travel_note", "")

        if isinstance(places, list):
            places_text = " -> ".join(str(place) for place in places)
        else:
            places_text = str(places)

        lines.append(f"### Day {day}: {region}")
        lines.append(f"- Weather city: {weather_city}")
        lines.append(f"- Route: {places_text}")

        if note:
            lines.append(f"- Travel note: {note}")

        if day in alert_days:
            alert = alert_days[day]
            risks = alert.get("risks", [])
            avoid = alert.get("avoid", [])
            recommend = alert.get("recommend", [])

            lines.append("- Weather-based adjustment:")

            if risks:
                lines.append(f"  - Alert risks: {', '.join(risks)}")

            if avoid:
                lines.append(f"  - Avoid: {', '.join(avoid)}")

            if recommend:
                lines.append(f"  - Recommended: {', '.join(recommend)}")

        lines.append("")

    return "\n".join(lines)


def format_budget(allocation):
    if not allocation:
        return "Budget allocation is not available."

    lines = [
        f"- Total Budget: {format_money(allocation.get('total_budget'))}",
        f"- Buffer: {format_money(allocation.get('buffer'))}",
        f"- Usable Budget: {format_money(allocation.get('usable_budget'))}",
        "",
        "### Category-wise Budget",
        f"- Stay Total: {format_money(allocation.get('stay_total'))}",
        f"- Stay Limit Per Night: {format_money(allocation.get('stay_per_night_limit'))}",
        f"- Food Total: {format_money(allocation.get('food_total'))}",
        f"- Food Per Day: {format_money(allocation.get('food_per_day_limit'))}",
        f"- Food Per Person Per Day: {format_money(allocation.get('food_per_person_per_day_limit'))}",
        f"- Transport Total: {format_money(allocation.get('transport_total'))}",
        f"- Transport Per Day: {format_money(allocation.get('transport_per_day_limit'))}",
        f"- Activities Total: {format_money(allocation.get('activities_total'))}",
        f"- Activities Per Day: {format_money(allocation.get('activities_per_day_limit'))}"
    ]

    return "\n".join(lines)


def format_weather(weather_info, daily_weather):
    if daily_weather:
        lines = []

        for item in daily_weather:
            day = item.get("day")
            city = item.get("city")
            weather = item.get("weather", {})

            lines.append(f"### Day {day}: {city}")
            lines.append(f"- Source: {weather.get('source', 'N/A')}")
            lines.append(f"- API Success: {weather.get('success', False)}")

            if weather.get("success") is True:
                lines.append(f"- Summary: {weather.get('summary', 'N/A')}")
                lines.append(f"- Risk Level: {weather.get('risk_level', 'N/A')}")

                risks = weather.get("risks", [])
                avoid = weather.get("avoid", [])
                recommend = weather.get("recommend", [])

                if risks:
                    lines.append("- Risks: " + ", ".join(risks))

                if avoid:
                    lines.append("- Avoid: " + ", ".join(avoid))

                if recommend:
                    lines.append("- Recommended: " + ", ".join(recommend))
            else:
                lines.append("- Summary: OpenWeather data could not be retrieved for this city.")
                lines.append("- Weather-based planning note: Please verify weather separately before travel.")

            lines.append("")

        return "\n".join(lines)

    if not weather_info:
        return "OpenWeather information is not available."

    return (
        f"- Source: {weather_info.get('source', 'N/A')}\n"
        f"- Summary: {weather_info.get('summary', 'N/A')}"
    )


def format_activity_summary(activities, unsuitable):
    if not activities:
        return "No activities available."

    lines = []

    for activity in activities:
        name = activity.get("name", "Activity")
        region = activity.get("region", "Area")
        weather_city = activity.get("weather_city", "N/A")
        category = activity.get("category", "general")
        suitable_for = activity.get("suitable_for", "")

        lines.append(
            f"- {name} ({region}, weather city: {weather_city}) - {category}. {suitable_for}"
        )

    if unsuitable:
        lines.append("")
        lines.append("### Activities to Avoid")

        for item in unsuitable:
            lines.append(f"- {item}")

    return "\n".join(lines)


def itinerary_agent_node(state):
    destination = state.get("destination") or "the selected destination"
    duration = state.get("duration") or "planned"
    travelers = state.get("travelers") or "the selected number of"

    response = f"""
# Trip Summary

A {duration}-day trip to {str(destination).title()} has been planned for {travelers} traveler(s).

The plan considers:
- Suitable activities
- Day-wise movement
- City-wise OpenWeather checks
- Budget allocation
- Weather alert handling
- Practical trade-offs

---

# Weather Alert

{format_weather_alerts(state.get("weather_alert", False), state.get("weather_alerts", []))}

---

# Recommended Activities

{format_activity_summary(state.get("activity_options", []), state.get("unsuitable_activities", []))}

---

# Day-wise Itinerary

{format_transport_plan(state.get("transport_plan", []), state.get("weather_alerts", []))}

---

# Budget Summary

{format_budget(state.get("budget_allocation", {}))}

---

# Weather / OpenWeather API Notes

{format_weather(state.get("weather_info", {}), state.get("daily_weather", []))}

---

# Transport Feasibility

{format_list(state.get("transport_warnings", [])) if state.get("transport_warnings") else "- Places are grouped by region to reduce unnecessary travel."}

---

# Trade-offs Made

{format_list(state.get("tradeoffs", []))}

---

# Validation Notes

{format_list(state.get("validation_issues", [])) if state.get("validation_issues") else "- The plan is consistent with the available constraints."}

---

# Why This Plan Works

- The itinerary groups nearby places together.
- Weather is checked using city-level OpenWeather calls from the day-wise transport plan.
- Weather alerts are created only when OpenWeather returns actual risky weather values.
- The budget is divided into stay, food, transport, activities, and buffer.
- If OpenWeather fails, the plan clearly says weather data was unavailable instead of inventing seasonal assumptions.
"""

    state["final_itinerary"] = response.strip()
    state["final_response"] = response.strip()

    return state
