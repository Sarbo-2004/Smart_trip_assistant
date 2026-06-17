from tools.weather_tool import get_weather

def weather_agent_node(state):
    destination = state.get("destination")
    month = state.get("month")
    dates = state.get("dates")
    transport_plan = state.get("transport_plan", [])

    daily_weather = []
    all_risks = []
    weather_alerts = []
    weather_cache = {}

    for day_plan in transport_plan:
        day = day_plan.get("day")
        weather_city = day_plan.get("weather_city") or day_plan.get("region") or destination

        if weather_city in weather_cache:
            weather = weather_cache[weather_city]
        else:
            weather = get_weather(weather_city, month, dates)
            weather_cache[weather_city] = weather

        risks = weather.get("risks", [])
        all_risks.extend(risks)

        if weather.get("weather_alert") is True:
            weather_alerts.append({
                "day": day,
                "city": weather_city,
                "risks": risks,
                "avoid": weather.get("avoid", []),
                "recommend": weather.get("recommend", [])
            })

        daily_weather.append({
            "day": day,
            "city": weather_city,
            "region": day_plan.get("region"),
            "weather": weather
        })

    unique_risks = list(dict.fromkeys(all_risks))

    state["daily_weather"] = daily_weather
    state["weather_risks"] = unique_risks
    state["weather_alert"] = bool(weather_alerts)
    state["weather_alerts"] = weather_alerts

    if daily_weather:
        state["weather_info"] = {
            "source": "OpenWeatherMap API day-wise",
            "summary": "Weather was checked using the city planned for each travel day.",
            "daily_weather": daily_weather,
            "weather_alert": bool(weather_alerts),
            "weather_alerts": weather_alerts,
            "risk_level": "High" if len(unique_risks) >= 2 else "Medium" if unique_risks else "Low",
            "risks": unique_risks
        }
    else:
        weather = get_weather(destination, month, dates)
        state["weather_info"] = weather
        state["weather_risks"] = weather.get("risks", [])
        state["weather_alert"] = weather.get("weather_alert", False)
        state["weather_alerts"] = []

    return state