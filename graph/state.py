from typing import TypedDict, List, Dict

class TripState(TypedDict):
    user_query: str
    destination: str
    travel_dates: str
    duration_days: int
    budget: int
    travel_style: str
    weather_info: Dict
    destination_recommendations: List[str]
    activities: List[str]
    transport_plan: Dict
    cost_estimates: Dict
    risks: List[str]
    tradeoffs: List[str]
    decision_notes: List[str]
    itinerary: Dict
    replanning_required: bool