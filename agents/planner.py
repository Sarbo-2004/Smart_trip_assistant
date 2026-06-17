from langchain_core.messages import HumanMessage
from services.llm import GeminiService

class PlannerAgent:
    def __init__(self):
        self.llm = GeminiService()

    def extract_intent(self, state: dict) -> dict:
        prompt = f"""
        Extract trip planning information from the user query: "{state['user_query']}"
        Return JSON with: destination, travel_dates, duration_days, budget, travel_style
        """
        # For now, use simple extraction
        return state

    def detect_missing_info(self, state: dict) -> list:
        missing = []
        if not state.get('destination'):
            missing.append('destination')
        if not state.get('duration_days'):
            missing.append('duration_days')
        if not state.get('budget'):
            missing.append('budget')
        return missing

    def detect_constraint_changes(self, old_state: dict, new_state: dict) -> list:
        changed = []
        for key in ['budget', 'duration_days', 'destination', 'travel_style']:
            if old_state.get(key) != new_state.get(key):
                changed.append(key)
        return changed