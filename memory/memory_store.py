import json
import os
from datetime import datetime
from shared_state import TripState

MEMORY_FILE = 'trip_state.json'

def save_trip_state(state: TripState):
    """Save trip state to JSON file."""
    with open(MEMORY_FILE, 'w') as f:
        json.dump(state, f, indent=2, default=str)

def load_trip_state() -> TripState:
    """Load trip state from JSON file."""
    if not os.path.exists(MEMORY_FILE):
        return {}  # Return empty state if no file exists

    with open(MEMORY_FILE, 'r') as f:
        try:
            state = json.load(f)
            # Convert string dates back to proper format if needed
            return state
        except json.JSONDecodeError:
            return {}