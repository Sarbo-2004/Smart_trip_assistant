from shared_state import TripState

class ItineraryAgent:
    def __init__(self):
        self.output_items = []

    def structure_itinerary(self, state: TripState) -> dict:
        itinerary = {}
        current_day = 1
        total_cost = state['cost_estimates']['total_estimated_cost']

        for activity in state['itinerary']['activities'][:3]:
            itinerary[f'Day {current_day}'] = {
                'activities': [activity],
                'transport': state['transport_plan'].get('optimized_route', []),
                'notes': 'Cluster nearby activities for efficiency'
            }
            current_day += 1

        itinerary['Budget Summary'] = {
            'Total Estimated Cost': f"₹{round(total_cost, 2)}",
            'Status': 'Feasible' if state['declared_costs']['is_feasible'] else f'Over budget by ₹{-state[\"declared_costs\"][\"budget_gap\"]}'
        }

        itinerary['Trade-offs'] = state['tradeoffs']
        itinerary['Explanations'] = state['decision_notes']

        return itinerary