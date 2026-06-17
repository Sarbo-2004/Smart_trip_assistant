from shared_state import TripState
import json

def replanning_node(state: TripState) -> dict:
    """
    Handle replanning when constraints change.
    Detects which agents need to be rerun based on changed constraints.
    """
    changed_constraints = state.get('changed_constraints', [])

    # Determine which agents to rerun based on changed constraints
    agents_to_rerun = set()

    if 'budget' in changed_constraints or 'duration_days' in changed_constraints:
        agents_to_rerun.add('budget_agent')
        # If budget changes, might need to rerun destination and transport too
        if 'budget' in changed_constraints:
            agents_to_rerun.add('destination_agent')
            agents_to_rerun.add('transport_agent')

    if 'destination' in changed_constraints:
        agents_to_rerun.update(['destination_agent', 'transport_agent', 'budget_agent'])

    if 'duration_days' in changed_constraints:
        agents_to_rerun.update(['budget_agent'])

    if 'travel_style' in changed_constraints:
        agents_to_rerun.update(['destination_agent', 'budget_agent'])

    # If no specific constraints but replanning is triggered, rerun all except planner
    if not changed_constraints and state.get('replanning_required'):
        agents_to_rerun.update(['destination_agent', 'transport_agent', 'budget_agent'])

    return {
        'agents_to_rerun': list(agents_to_rerun),
        'replanning_required': True
    }