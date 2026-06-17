from tools.cost_tool import CostTool
from graph.state import TripState

class BudgetAgent:
    def __init__(self):
        self.cost_tool = CostTool()

    def estimate_budget(self, state: TripState) -> dict:
        if not state['destination'] or not state['duration_days']:
            return {}

        cost_estimates = self.cost_tool.estimate_costs(
            state['destination'],
            state['duration_days'],
            state.get('travel_style', 'budget')
        )

        # Check budget feasibility
        budget_gap = state['budget'] - cost_estimates['total_estimated_cost']
        is_feasible = budget_gap >= 0

        return {
            'cost_estimates': cost_estimates,
            'budget_gap': budget_gap,
            'is_feasible': is_feasible
        }