def calculate_budget(
    total_budget: float,
    duration: int,
    travelers: int,
    travel_style: str = None,
    weather_alert: bool = False,
    budget_mode: str = "fixed"
) -> dict:
    duration = int(duration or 1)
    travelers = int(travelers or 1)
    nights = max(duration - 1, 1)

    style = (travel_style or "").lower()

    if "luxury" in style:
        split = {
            "stay": 0.50,
            "food": 0.20,
            "transport": 0.15,
            "activities": 0.15
        }
    elif "budget" in style:
        split = {
            "stay": 0.32,
            "food": 0.28,
            "transport": 0.25,
            "activities": 0.15
        }
    else:
        split = {
            "stay": 0.40,
            "food": 0.25,
            "transport": 0.20,
            "activities": 0.15
        }

    buffer_percent = 0.15 if weather_alert else 0.10

    minimum_stay_total = 1000 * nights
    minimum_food_total = 400 * travelers * duration
    minimum_transport_total = 500 * duration
    minimum_activities_total = 300 * duration

    required_usable_from_stay = minimum_stay_total / split["stay"]
    required_usable_from_food = minimum_food_total / split["food"]
    required_usable_from_transport = minimum_transport_total / split["transport"]
    required_usable_from_activities = minimum_activities_total / split["activities"]

    minimum_usable_budget = max(
        required_usable_from_stay,
        required_usable_from_food,
        required_usable_from_transport,
        required_usable_from_activities
    )

    minimum_recommended_budget = round(
        minimum_usable_budget / (1 - buffer_percent),
        2
    )

    if budget_mode == "minimum_possible" and not total_budget:
        total_budget = minimum_recommended_budget
        estimated_minimum_mode = True
    else:
        total_budget = float(total_budget or 0)
        estimated_minimum_mode = False

    if total_budget <= 0:
        return {
            "budget_status": "missing",
            "budget_feasible": False,
            "budget_issues": ["Budget is missing."],
            "budget_allocation": {},
            "minimum_recommended_budget": minimum_recommended_budget,
            "budget_gap": minimum_recommended_budget,
            "budget_mode": budget_mode,
            "tradeoffs": [
                "Budget is missing. Ask the user for total budget."
            ]
        }

    buffer = round(total_budget * buffer_percent, 2)
    usable_budget = total_budget - buffer

    stay_total = round(usable_budget * split["stay"], 2)
    food_total = round(usable_budget * split["food"], 2)
    transport_total = round(usable_budget * split["transport"], 2)
    activities_total = round(usable_budget * split["activities"], 2)

    allocation = {
        "total_budget": round(total_budget, 2),
        "buffer": buffer,
        "usable_budget": round(usable_budget, 2),

        "stay_total": stay_total,
        "stay_per_night_limit": round(stay_total / nights, 2),

        "food_total": food_total,
        "food_per_day_limit": round(food_total / duration, 2),
        "food_per_person_per_day_limit": round(
            food_total / duration / travelers,
            2
        ),

        "transport_total": transport_total,
        "transport_per_day_limit": round(transport_total / duration, 2),

        "activities_total": activities_total,
        "activities_per_day_limit": round(activities_total / duration, 2)
    }

    budget_gap = max(
        0,
        round(minimum_recommended_budget - total_budget, 2)
    )

    budget_issues = []

    if allocation["stay_per_night_limit"] < 1000:
        budget_issues.append("Stay budget per night is very low.")

    if allocation["food_per_person_per_day_limit"] < 400:
        budget_issues.append("Food budget per person per day is very low.")

    if allocation["transport_per_day_limit"] < 500:
        budget_issues.append("Transport budget per day is very low.")

    if allocation["activities_per_day_limit"] < 300:
        budget_issues.append("Activity budget per day is very low.")

    if estimated_minimum_mode:
        budget_status = "estimated_minimum"
        budget_feasible = True
        budget_issues = []

    elif len(budget_issues) >= 2:
        budget_status = "not_feasible"
        budget_feasible = False

    elif len(budget_issues) == 1:
        budget_status = "feasible_with_constraints"
        budget_feasible = True

    else:
        budget_status = "feasible"
        budget_feasible = True

    if budget_status == "not_feasible":
        tradeoffs = [
            f"Increase total budget to at least INR {minimum_recommended_budget}.",
            f"Current budget gap is around INR {budget_gap}.",
            "Reduce trip duration.",
            "Limit the trip to one city or nearby region.",
            "Remove paid activities.",
            "Use budget stays and local/public transport.",
            "Avoid long-distance private cab movement."
        ]

    elif budget_status == "estimated_minimum":
        tradeoffs = [
            "This is the estimated minimum workable budget.",
            "Use budget stays.",
            "Use local food options instead of premium restaurants.",
            "Limit paid activities.",
            "Use local, shared, or public transport.",
            "Keep the itinerary compact.",
            "Avoid luxury stays and full-day private cabs."
        ]

    elif budget_status == "feasible_with_constraints":
        tradeoffs = [
            f"Keep stay within INR {allocation['stay_per_night_limit']} per night.",
            f"Keep food around INR {allocation['food_per_person_per_day_limit']} per person per day.",
            f"Keep local transport within INR {allocation['transport_per_day_limit']} per day.",
            f"Keep activities around INR {allocation['activities_per_day_limit']} per day.",
            "Prefer budget stays.",
            "Limit paid activities.",
            "Group nearby locations to reduce transport cost."
        ]

    else:
        tradeoffs = [
            f"Keep stay within INR {allocation['stay_per_night_limit']} per night.",
            f"Keep food around INR {allocation['food_per_person_per_day_limit']} per person per day.",
            f"Keep local transport within INR {allocation['transport_per_day_limit']} per day.",
            f"Keep activities around INR {allocation['activities_per_day_limit']} per day.",
            f"Keep INR {buffer} as buffer for price changes or weather-related changes."
        ]

    return {
        "budget_status": budget_status,
        "budget_feasible": budget_feasible,
        "budget_issues": budget_issues,
        "budget_allocation": allocation,
        "minimum_recommended_budget": minimum_recommended_budget,
        "budget_gap": budget_gap,
        "budget_mode": budget_mode,
        "tradeoffs": tradeoffs
    }