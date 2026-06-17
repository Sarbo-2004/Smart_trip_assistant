from langgraph.graph import StateGraph, END
from graph.state import TripState

from nodes.input_processor import input_processor_node
from nodes.clarification import clarification_node
from nodes.replanner import replanner_node, replan_route
from nodes.validator import validator_node

from agents.planner import planner_node, planner_route
from agents.destination_agent import destination_agent_node
from agents.transport_agent import transport_agent_node
from agents.weather_agent import weather_agent_node
from agents.budget_agent import budget_agent_node
from agents.itinerary_agent import itinerary_agent_node


def build_workflow():
    graph = StateGraph(TripState)

    graph.add_node("input_processor", input_processor_node)
    graph.add_node("planner", planner_node)
    graph.add_node("clarification", clarification_node)
    graph.add_node("replanner", replanner_node)

    graph.add_node("destination", destination_agent_node)
    graph.add_node("transport", transport_agent_node)
    graph.add_node("weather", weather_agent_node)
    graph.add_node("budget", budget_agent_node)
    graph.add_node("validator", validator_node)
    graph.add_node("itinerary", itinerary_agent_node)

    graph.set_entry_point("input_processor")

    graph.add_edge("input_processor", "planner")

    graph.add_conditional_edges(
        "planner",
        planner_route,
        {
            "clarify": "clarification",
            "replan": "replanner",
            "plan": "destination"
        }
    )

    graph.add_edge("clarification", END)

    graph.add_conditional_edges(
        "replanner",
        replan_route,
        {
            "destination": "destination",
            "transport": "transport",
            "weather": "weather",
            "budget": "budget",
            "itinerary": "itinerary"
        }
    )

    graph.add_edge("destination", "transport")
    graph.add_edge("transport", "weather")
    graph.add_edge("weather", "budget")
    graph.add_edge("budget", "validator")
    graph.add_edge("validator", "itinerary")
    graph.add_edge("itinerary", END)

    return graph.compile()


TRIP_WORKFLOW = build_workflow()