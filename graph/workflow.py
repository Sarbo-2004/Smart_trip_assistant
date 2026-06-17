from typing import Literal
from langgraph.graph import StateGraph, START, END
from graph.state import TripState
from agents.planner import PlannerAgent
from agents.weather_agent import WeatherAgent
from agents.destination_agent import DestinationAgent
from agents.transport_agent import TransportAgent
from agents.budget_agent import BudgetAgent
from agents.itinerary_agent import ItineraryAgent
from nodes.budget_check import budget_feasibility_check
from nodes.replanner import replanning_node

def create_trip_planner_workflow():
    """Create the LangGraph workflow for trip planning."""

    # Initialize agents
    planner = PlannerAgent()
    weather_agent = WeatherAgent()
    destination_agent = DestinationAgent()
    transport_agent = TransportAgent()
    budget_agent = BudgetAgent()
    itinerary_agent = ItineraryAgent()

    # Create workflow
    workflow = StateGraph(TripState)

    # Add nodes
    workflow.add_node("planner", lambda state: planner.extract_intent(state))
    workflow.add_node("weather_agent", lambda state: weather_agent.process_weather(state))
    workflow.add_node("destination_agent", lambda state: destination_agent.get_recommendations(state))
    workflow.add_node("transport_agent", lambda state: transport_agent.optimize_transport(state))
    workflow.add_node("budget_agent", lambda state: budget_agent.estimate_budget(state))
    workflow.add_node("itinerary_agent", lambda state: itinerary_agent.structure_itinerary(state))
    workflow.add_node("budget_check", budget_feasibility_check)
    workflow.add_node("replanner", replanning_node)

    # Define edges
    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "weather_agent")
    workflow.add_edge("weather_agent", "destination_agent")
    workflow.add_edge("destination_agent", "transport_agent")
    workflow.add_edge("transport_agent", "budget_agent")
    workflow.add_edge("budget_agent", "budget_check")

    # Conditional edges from budget_check
    workflow.add_conditional_edges(
        "budget_check",
        budget_feasibility_check,
        {
            "FEASIBLE": "itinerary_agent",
            "NOT_FEASIBLE": "replanner"
        }
    )

    # From replanner, go back to affected agents
    workflow.add_conditional_edges(
        "replanner",
        lambda state: state.get('agents_to_rerun', []),
        {
            "destination_agent": "destination_agent",
            "transport_agent": "transport_agent",
            "budget_agent": "budget_agent",
            "weather_agent": "weather_agent",
            "itinerary_agent": "itinerary_agent"
        }
    )

    # Add edges from agents back to budget_check for reruns
    workflow.add_edge("destination_agent", "transport_agent")
    workflow.add_edge("transport_agent", "budget_agent")
    workflow.add_edge("budget_agent", "budget_check")

    # Final edge to END
    workflow.add_edge("itinerary_agent", END)

    return workflow.compile()

# Create the workflow instance
app = create_trip_planner_workflow()