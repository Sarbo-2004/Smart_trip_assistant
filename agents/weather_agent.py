from tools.weather_tool import WeatherTool
from graph.state import TripState

class WeatherAgent:
    def __init__(self):
        self.weather_tool = WeatherTool()

    def process_weather(self, state: TripState) -> dict:
        if not state['destination'] or not state['travel_dates']:
            return {}

        date = state['travel_dates']  # In production, would parse specific dates
        weather_data = self.weather_tool.get_weather(state['destination'], date)

        updated_weather = {
            'temperature': weather_data['temperature'],
            'rain_probability': weather_data['rain_probability'],
            'warnings': weather_data['warnings']
        }

        # Add weather-based risks
        state['risks'].extend(weather_data['warnings'])

        return updated_weather