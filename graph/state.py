from typing import TypedDict, List, Dict, Any, Optional


class TripState(TypedDict, total=False):
    # Latest user message and chat history
    user_input: str
    chat_history: List[Dict[str, str]]

    last_processed_user_input: str
    weather_replan_done: bool
    destination_recommendations: List[Dict[str, Any]]

    # Core trip fields
    destination: Optional[str]
    origin_city: Optional[str]
    dates: Optional[str]
    month: Optional[str]
    duration: Optional[int]
    travelers: Optional[int]

    # Budget fields
    budget: Optional[float]
    budget_type: Optional[str]          # total / per_head
    budget_mode: Optional[str]          # fixed / minimum_possible
    per_head_budget: Optional[float]

    # Preferences
    travel_style: Optional[str]
    preferences: List[str]

    # Planner control fields
    planning_mode: str                  # fixed_destination / destination_discovery
    next_agent: str
    planner_reason: str
    final_ready: bool
    stop_reason: str
    awaiting_clarification_for:str

    # Loop control
    iteration_count: int
    max_iterations: int
    agent_call_history: List[str]
    completed_agents: List[str]
    agents_to_rerun: List[str]

    # Change tracking
    updated_fields: List[str]
    missing_fields: List[str]
    needs_replanning: bool

    # Destination Agent output
    suggested_regions: List[str]
    activity_options: List[Dict[str, Any]]
    unsuitable_activities: List[str]
    destination_agent_done: bool

    # Transport Agent output
    transport_plan: List[Dict[str, Any]]
    transport_warnings: List[str]
    transport_agent_done: bool

    # Weather Agent output
    weather_info: Dict[str, Any]
    daily_weather: List[Dict[str, Any]]
    weather_risks: List[str]
    weather_alert: bool
    weather_alerts: List[Dict[str, Any]]
    weather_agent_done: bool

    # Budget Agent output
    budget_allocation: Dict[str, Any]
    budget_status: str
    budget_feasible: bool
    budget_issues: List[str]
    minimum_recommended_budget: float
    budget_gap: float
    budget_action: str                  # continue / continue_with_constraints / stop_and_ask_user
    replanning_required: bool
    replanning_suggestions: List[str]
    budget_explanation: str
    tradeoffs: List[str]
    budget_agent_done: bool

    # Validator output
    validation_status: str
    validation_issues: List[str]
    validator_done: bool

    # Final output
    final_itinerary: str
    final_response: str
    clarification_question: str
    itinerary_agent_done: bool

    # Error/debug fields
    llm_extraction_error: str
    data_quality_issues: List[str]