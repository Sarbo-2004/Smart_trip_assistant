class CostTool:
    def estimate_costs(self, destination: str, duration_days: int, travel_style: str) -> dict:
        # Mock cost estimates for Goa
        cost_brackets = {
            'budget': {'accommodation': 1200, 'food': 800, 'transport': 400, 'activities': 600},
            'mid-range': {'accommodation': 2200, 'food': 1200, 'transport': 600, 'activities': 1000},
            'luxury': {'accommodation': 4500, 'food': 2000, 'transport': 1200, 'activities': 1800}
        }

        bracket = 'mid-range' if travel_style == 'mid-range' else 'budget'
        costs = cost_brackets[bracket]
        total_cost = sum(costs.values()) * duration_days / 10  # Scale per day

        return {
            'budget': cost_brackets[bracket],
            'per_day': {k: v/10 for k, v in costs.items()},
            'total_estimated_cost': round(total_cost, 2),
            'cost_breakdown': costs
        }