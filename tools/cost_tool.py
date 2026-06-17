def calculate_budget(total_budget: float, duration: int, travelers: int, travel_style: str = None, weather_alert: bool = False) -> dict:
    total_budget = float(total_budget or 0)
    duration = int(duration or 1)
    travelers = int(travelers or 1)
    nights = max(duration - 1, 1)

    if total_budget <= 0:
        return {
            "budget_status": "missing",
            "budget_feasible": False,
            "budget_issues": ["Budget is missing."],
            "budget_allocation": {},
            "tradeoffs": ["Budget is missing, ask user for total budget."]
        }

    style = (travel_style or "").lower()

    if "luxury" in style:
        split = {"stay": 0.50, "food": 0.20, "transport": 0.15, "activities": 0.15}
    elif "budget" in style:
        split = {"stay": 0.32, "food": 0.28, "transport": 0.25, "activities": 0.15}
    else:
        split = {"stay": 0.40, "food": 0.25, "transport": 0.20, "activities": 0.15}

    buffer_percent = 0.15 if weather_alert else 0.10
    buffer = round(total_budget * buffer_percent, 2)
    usable_budget = total_budget - buffer

    stay_total = round(usable_budget * split["stay"], 2)
    food_total = round(usable_budget * split["food"], 2)
    transport_total = round(usable_budget * split["transport"], 2)
    activities_total = round(usable_budget * split["activities"], 2)

    allocation = {
        "total_budget": total_budget,
        "buffer": buffer,
        "usable_budget": round(usable_budget, 2),
        "stay_total": stay_total,
        "stay_per_night_limit": round(stay_total / nights, 2),
        "food_total": food_total,
        "food_per_day_limit": round(food_total / duration, 2),
        "food_per_person_per_day_limit": round(food_total / duration / travelers, 2),
        "transport_total": transport_total,
        "transport_per_day_limit": round(transport_total / duration, 2),
        "activities_total": activities_total,
        "activities_per_day_limit": round(activities_total / duration, 2)
    }

    budget_issues = []

    if allocation["stay_per_night_limit"] < 1000:
        budget_issues.append("Stay budget per night is very low.")

    if allocation["food_per_person_per_day_limit"] < 400:
        budget_issues.append("Food budget per person per day is very low.")

    if allocation["transport_per_day_limit"] < 500:
        budget_issues.append("Transport budget per day is very low.")

    if allocation["activities_per_day_limit"] < 300:
        budget_issues.append("Activity budget per day is very low.")

    if weather_alert and buffer < total_budget * 0.15:
        budget_issues.append("Weather alert requires a larger buffer.")

    if len(budget_issues) >= 2:
        budget_status = "not_feasible"
        budget_feasible = False
    elif len(budget_issues) == 1:
        budget_status = "feasible_with_constraints"
        budget_feasible = True
    else:
        budget_status = "feasible"
        budget_feasible = True

    tradeoffs = [
        f"Keep stay within INR {allocation['stay_per_night_limit']} per night.",
        f"Keep food around INR {allocation['food_per_person_per_day_limit']} per person per day.",
        f"Keep local transport within INR {allocation['transport_per_day_limit']} per day.",
        f"Keep activities around INR {allocation['activities_per_day_limit']} per day.",
        f"Keep INR {buffer} as buffer for price changes or weather-related changes."
    ]

    if budget_issues:
        tradeoffs.extend([
            "Reduce paid activities.",
            "Prefer budget stays.",
            "Group nearby locations to reduce transport cost.",
            "Avoid private transport for the full day unless necessary."
        ])

    return {
        "budget_status": budget_status,
        "budget_feasible": budget_feasible,
        "budget_issues": budget_issues,
        "budget_allocation": allocation,
        "tradeoffs": tradeoffs
    }