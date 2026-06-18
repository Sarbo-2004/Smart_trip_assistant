from collections import defaultdict


def get_day_weather_city(day_activities, fallback_destination):
    for activity in day_activities:
        weather_city = activity.get("weather_city")

        if weather_city:
            return weather_city

    for activity in day_activities:
        region = activity.get("region")

        if region:
            region = str(region).strip()

            if "/" in region:
                return region.split("/")[0].strip()

            if "," in region:
                return region.split(",")[0].strip()

            return region

    return fallback_destination


def build_transport_plan(
    destination: str,
    duration: int,
    activities: list,
    travel_style: str,
    weather_risks: list,
    budget_allocation: dict = None,
    budget_status: str = "",
    weather_alert: bool = False
) -> dict:
    grouped = defaultdict(list)

    for activity in activities:
        region = activity.get("region") or "Main Area"
        grouped[region].append(activity)

    regions = list(grouped.keys())
    days = max(int(duration or 1), 1)

    transport_plan = []
    warnings = []

    if len(regions) > days:
        warnings.append(
            "There are more regions than available days, so some regions should be combined or skipped."
        )

    if weather_risks:
        warnings.append(
            "Weather risks detected, so outdoor-heavy and travel-heavy days should be reduced."
        )

    if weather_alert:
        warnings.append(
            "Weather alert is active, so the plan should keep movement lighter and flexible."
        )

    if budget_status in ["not_feasible", "feasible_with_constraints", "estimated_minimum"]:
        warnings.append(
            "Budget constraints detected, so the itinerary should avoid unnecessary long-distance movement."
        )

    style = (travel_style or "").lower()

    if "relaxed" in style or "couple" in style:
        max_places_per_day = 3
    elif budget_status in ["feasible_with_constraints", "estimated_minimum"]:
        max_places_per_day = 3
    elif weather_alert:
        max_places_per_day = 3
    else:
        max_places_per_day = 4

    day = 1

    for region in regions:
        if day > days:
            warnings.append(
                f"{region} may be skipped or merged due to limited trip duration."
            )
            continue

        day_activities = grouped[region][:max_places_per_day]

        places = [
            activity.get("name")
            for activity in day_activities
            if activity.get("name")
        ]

        weather_city = get_day_weather_city(
            day_activities=day_activities,
            fallback_destination=destination
        )

        transport_plan.append({
            "day": day,
            "region": region,
            "weather_city": weather_city,
            "places_order": places,
            "travel_note": f"{region} places are grouped together to reduce unnecessary travel."
        })

        day += 1

    if transport_plan:
        fallback_city = transport_plan[-1].get("weather_city") or destination
    else:
        fallback_city = destination

    while day <= days:
        transport_plan.append({
            "day": day,
            "region": "Flexible / nearby area",
            "weather_city": fallback_city,
            "places_order": [
                "Relaxed local exploration",
                "Cafe or market visit"
            ],
            "travel_note": "Kept light to avoid overloading the trip."
        })

        day += 1

    return {
        "transport_plan": transport_plan,
        "transport_warnings": warnings
    }