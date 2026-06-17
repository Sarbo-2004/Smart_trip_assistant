import os
from datetime import datetime

class WeatherTool:
    def __init__(self):
        self.api_key = os.getenv('OPENWEATHER_API_KEY')
        if not self.api_key:
            raise ValueError('OPENWEATHER_API_KEY not found in environment variables')

    def get_weather(self, destination: str, date: str) -> dict:
        """Return mocked weather data.
        In a real implementation you would call the OpenWeatherMap API.
        """
        # Simple mock: warn about monsoon if date is on/after 10 June 2026
        monsoon_warning = (
            ['Heavy monsoon season approaching']
            if datetime.fromisoformat(date) >= datetime(2026, 6, 10)
            else []
        )
        return {
            'temperature': '28°C',
            'rain_probability': '10%',
            'warnings': monsoon_warning,
            'weather_summary': 'Hot and humid with afternoon showers possible'
        }
