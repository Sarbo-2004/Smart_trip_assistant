from tools.distance_tool import DistanceTool
from graph.state import TripState

class TransportAgent:
    def __init__(self):
        self.distance_tool = DistanceTool()

    def optimize_transport(self, state: TripState) -> dict:
        if not state['activities']:
            return {}

        # Cluster activities by proximity
        optimized_route = self.distance_tool.optimize_route(state['activities'])

        return {
            'transport_plan': optimized_route,
            'recommended_transport': 'Private taxi for group',
            'estimated_cost': 1500  # Mock estimate
        }