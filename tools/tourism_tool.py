from services.llm import llm_json


def get_attractions(destination: str, travel_style: str, preferences: list, weather_risks: list) -> dict:
    prompt = f"""
Return only valid JSON.

Suggest suitable regions and activities for a trip.

Destination: {destination}
Travel style: {travel_style}
Preferences: {preferences}
Weather risks: {weather_risks}

Important:
- Each activity must include weather_city.
- weather_city must be a valid city/locality name suitable for OpenWeather API.
- Do not use broad state names as weather_city.
- For broad destinations, use the nearest practical city for each activity.

Return JSON format:
{{
  "suggested_regions": ["region1", "region2"],
  "activity_options": [
    {{
      "name": "activity/place name",
      "region": "region or area name",
      "weather_city": "nearest valid city name for OpenWeather API",
      "category": "heritage/food/beach/adventure/relaxed/culture",
      "suitable_for": "short reason",
      "weather_safe": true
    }}
  ],
  "unsuitable_activities": ["activity to avoid"]
}}
"""

    result = llm_json(prompt)

    if result.get("activity_options"):
        fixed_activities = []

        for activity in result.get("activity_options", []):
            if not activity.get("weather_city"):
                activity["weather_city"] = activity.get("region") or destination
            fixed_activities.append(activity)

        result["activity_options"] = fixed_activities
        return result

    destination_lower = (destination or "").lower()

    if "goa" in destination_lower:
        return {
            "suggested_regions": ["North Goa", "Central Goa", "South Goa"],
            "activity_options": [
                {"name": "Fort Aguada", "region": "North Goa", "weather_city": "Candolim", "category": "heritage", "suitable_for": "couple/family sightseeing", "weather_safe": True},
                {"name": "Calangute Beach", "region": "North Goa", "weather_city": "Calangute", "category": "beach", "suitable_for": "short beach visit", "weather_safe": False},
                {"name": "Baga cafes", "region": "North Goa", "weather_city": "Baga", "category": "food", "suitable_for": "relaxed evening", "weather_safe": True},
                {"name": "Fontainhas", "region": "Central Goa", "weather_city": "Panaji", "category": "culture", "suitable_for": "walkable heritage area", "weather_safe": True},
                {"name": "Old Goa Churches", "region": "Central Goa", "weather_city": "Old Goa", "category": "heritage", "suitable_for": "cultural visit", "weather_safe": True},
                {"name": "Palolem Beach", "region": "South Goa", "weather_city": "Canacona", "category": "beach", "suitable_for": "relaxed scenic visit", "weather_safe": False}
            ],
            "unsuitable_activities": ["Water sports during heavy rain"]
        }

    if "rajasthan" in destination_lower:
        return {
            "suggested_regions": ["Jaipur", "Ajmer / Pushkar", "Udaipur"],
            "activity_options": [
                {"name": "Hawa Mahal", "region": "Jaipur", "weather_city": "Jaipur", "category": "heritage", "suitable_for": "iconic sightseeing", "weather_safe": True},
                {"name": "City Palace Jaipur", "region": "Jaipur", "weather_city": "Jaipur", "category": "heritage", "suitable_for": "history and culture", "weather_safe": True},
                {"name": "Jantar Mantar", "region": "Jaipur", "weather_city": "Jaipur", "category": "heritage", "suitable_for": "short guided visit", "weather_safe": True},
                {"name": "Amber Fort", "region": "Jaipur", "weather_city": "Jaipur", "category": "heritage", "suitable_for": "fort visit", "weather_safe": True},
                {"name": "Pushkar Lake", "region": "Ajmer / Pushkar", "weather_city": "Pushkar", "category": "culture", "suitable_for": "relaxed cultural visit", "weather_safe": True},
                {"name": "Ajmer Sharif Dargah", "region": "Ajmer / Pushkar", "weather_city": "Ajmer", "category": "culture", "suitable_for": "spiritual/cultural visit", "weather_safe": True},
                {"name": "Lake Pichola", "region": "Udaipur", "weather_city": "Udaipur", "category": "relaxed", "suitable_for": "scenic evening", "weather_safe": True},
                {"name": "City Palace Udaipur", "region": "Udaipur", "weather_city": "Udaipur", "category": "heritage", "suitable_for": "history and architecture", "weather_safe": True}
            ],
            "unsuitable_activities": ["Too many far-apart cities in a short low-budget trip"]
        }

    if "jaipur" in destination_lower:
        return {
            "suggested_regions": ["Old City", "Amber Area", "Market Area"],
            "activity_options": [
                {"name": "Hawa Mahal", "region": "Old City", "weather_city": "Jaipur", "category": "heritage", "suitable_for": "iconic sightseeing", "weather_safe": True},
                {"name": "City Palace", "region": "Old City", "weather_city": "Jaipur", "category": "heritage", "suitable_for": "history and culture", "weather_safe": True},
                {"name": "Jantar Mantar", "region": "Old City", "weather_city": "Jaipur", "category": "heritage", "suitable_for": "short guided visit", "weather_safe": True},
                {"name": "Amber Fort", "region": "Amber Area", "weather_city": "Jaipur", "category": "heritage", "suitable_for": "fort visit", "weather_safe": True},
                {"name": "Johari Bazaar", "region": "Market Area", "weather_city": "Jaipur", "category": "shopping", "suitable_for": "local market experience", "weather_safe": True}
            ],
            "unsuitable_activities": ["Afternoon outdoor sightseeing during extreme heat"]
        }

    if "manali" in destination_lower:
        return {
            "suggested_regions": ["Old Manali", "Mall Road", "Solang Valley"],
            "activity_options": [
                {"name": "Old Manali cafes", "region": "Old Manali", "weather_city": "Manali", "category": "food", "suitable_for": "relaxed visit", "weather_safe": True},
                {"name": "Mall Road", "region": "Mall Road", "weather_city": "Manali", "category": "shopping", "suitable_for": "easy evening walk", "weather_safe": True},
                {"name": "Hadimba Temple", "region": "Old Manali", "weather_city": "Manali", "category": "heritage", "suitable_for": "short sightseeing", "weather_safe": True},
                {"name": "Solang Valley", "region": "Solang Valley", "weather_city": "Manali", "category": "adventure", "suitable_for": "scenic/adventure visit", "weather_safe": False}
            ],
            "unsuitable_activities": ["Long road-heavy plans during snow or heavy rain"]
        }

    return {
        "suggested_regions": ["Main city area", "Nearby attractions"],
        "activity_options": [
            {"name": "Main sightseeing area", "region": "Main city area", "weather_city": destination, "category": "sightseeing", "suitable_for": "general visit", "weather_safe": True},
            {"name": "Local food market", "region": "Main city area", "weather_city": destination, "category": "food", "suitable_for": "local experience", "weather_safe": True},
            {"name": "Cultural attraction", "region": "Nearby attractions", "weather_city": destination, "category": "culture", "suitable_for": "learning and exploration", "weather_safe": True}
        ],
        "unsuitable_activities": []
    }