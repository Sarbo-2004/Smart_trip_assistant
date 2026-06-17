from typing import TypedDict, List, Dict, Any, Optional


class TripState(TypedDict, total=False):
    user_input: str
    chat_history: List[Dict[str, str]]

    destination: Optional[str]
    dates: Optional[str]
    month: Optional[str]
    duration: Optional[int]
    budget: Optional[float]
    budget_type: Optional[str]
    per_head_budget: Optional[float]
    travelers: Optional[int]
    travel_style: Optional[str]
    preferences: List[str]

    updated_fields: List[str]
    missing_fields: List[str]
    needs_replanning: bool
    route_decision: str
    replan_route: str
    affected_agents: List[str]

    suggested_regions: List[str]
    activity_options: List[Dict[str, Any]]
    unsuitable_activities: List[str]

    transport_plan: List[Dict[str, Any]]
    transport_warnings: List[str]

    weather_info: Dict[str, Any]
    daily_weather: List[Dict[str, Any]]
    weather_risks: List[str]
    weather_alert: bool
    weather_alerts: List[Dict[str, Any]]

    budget_allocation: Dict[str, Any]
    budget_status: str
    budget_explanation: str
    budget_feasible: bool
    budget_issues: List[str]
    tradeoffs: List[str]

    validation_status: str
    validation_issues: List[str]

    final_itinerary: str
    final_response: str
    clarification_question: str