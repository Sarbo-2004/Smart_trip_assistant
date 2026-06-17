from tools.tourism_tool import TourismTool
from graph.state import TripState

class DestinationAgent:
    def __init__(self):
        self.tourism_tool = TourismTool()

    def get_recommendations(self, state: TripState) -> dict:
        if not state['destination']:
            return {}

        recommendations = self.tourism_tool.get_recommendations(
            state['destination'],
            state.get('travel_dates', '').lower(),
            state.get('travel_style', 'budget')
        )

        # Add seasonal filtering
        if 'june' in state.get('travel_dates', '').lower():
            # Merge seasonal recommendations with any existing recommendations
            recommendations['recommendations'] = recommendations.get('recommendations', []) + \
                state.get('destination_recommendations', [])

        return recommendations