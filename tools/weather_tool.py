import os
import requests
import certifi
import urllib3
from dotenv import load_dotenv

load_dotenv()

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY") or os.getenv("WEATHER_API_KEY")
OPENWEATHER_VERIFY_SSL = os.getenv("OPENWEATHER_VERIFY_SSL", "true").lower() == "true"

if not OPENWEATHER_VERIFY_SSL:
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def get_weather(city: str, month: str = None, dates: str = None) -> dict:
    if not OPENWEATHER_API_KEY:
        return {
            "source": "openweather_api_key_missing",
            "success": False,
            "weather_alert": False,
            "summary": "OpenWeather API key is missing. Please set OPENWEATHER_API_KEY in .env.",
            "risk_level": "Unavailable",
            "risks": ["Weather API key missing"],
            "avoid": [],
            "recommend": ["Add OpenWeather API key and restart the app."]
        }

    if not city:
        return {
            "source": "city_missing",
            "success": False,
            "weather_alert": False,
            "summary": "City is missing, so OpenWeather API cannot be called.",
            "risk_level": "Unavailable",
            "risks": ["City missing"],
            "avoid": [],
            "recommend": ["Provide a valid city name for weather lookup."]
        }

    try:
        url = "https://api.openweathermap.org/data/2.5/weather"

        params = {
            "q": city,
            "appid": OPENWEATHER_API_KEY,
            "units": "metric"
        }

        verify_value = certifi.where() if OPENWEATHER_VERIFY_SSL else False

        response = requests.get(
            url,
            params=params,
            timeout=20,
            verify=verify_value
        )

        if response.status_code != 200:
            return {
                "source": "openweather_api_failed",
                "success": False,
                "weather_alert": False,
                "api_location_used": city,
                "status_code": response.status_code,
                "summary": f"OpenWeather API failed for '{city}'. Response: {response.text}",
                "risk_level": "Unavailable",
                "risks": ["OpenWeather API request failed"],
                "avoid": [],
                "recommend": ["Check city name, API key, and OpenWeather account status."]
            }

        data = response.json()

        weather = data.get("weather", [{}])[0]
        main = data.get("main", {})
        wind = data.get("wind", {})
        clouds = data.get("clouds", {})
        rain = data.get("rain", {})
        snow = data.get("snow", {})

        condition = weather.get("description", "Not available")
        temperature = main.get("temp")
        feels_like = main.get("feels_like")
        humidity = main.get("humidity")
        pressure = main.get("pressure")
        wind_speed = wind.get("speed")
        cloudiness = clouds.get("all")
        rain_1h = rain.get("1h", 0)
        rain_3h = rain.get("3h", 0)
        snow_1h = snow.get("1h", 0)
        snow_3h = snow.get("3h", 0)

        risks = []

        if temperature is not None and temperature >= 35:
            risks.append("High heat")

        if humidity is not None and humidity >= 80:
            risks.append("High humidity")

        if rain_1h or rain_3h:
            risks.append("Rain")

        if snow_1h or snow_3h:
            risks.append("Snow")

        if wind_speed is not None and wind_speed >= 10:
            risks.append("Strong wind")

        weather_alert = len(risks) > 0

        if len(risks) >= 2:
            risk_level = "High"
        elif risks:
            risk_level = "Medium"
        else:
            risk_level = "Low"

        avoid = []
        recommend = []

        if "High heat" in risks:
            avoid.append("Long afternoon outdoor sightseeing")
            recommend.append("Move outdoor sightseeing to early morning or evening")

        if "Rain" in risks:
            avoid.append("Outdoor-only itinerary")
            recommend.append("Keep indoor backup activities")

        if "High humidity" in risks:
            avoid.append("Overloaded walking-heavy schedule")
            recommend.append("Add hydration and rest breaks")

        if "Strong wind" in risks:
            avoid.append("Exposed outdoor viewpoints during windy periods")
            recommend.append("Check local weather before outdoor movement")

        if "Snow" in risks:
            avoid.append("Long road-heavy mountain travel without local advisory")
            recommend.append("Keep buffer time and verify road conditions")

        if not recommend:
            recommend.append("Outdoor sightseeing is generally manageable based on current OpenWeather data")

        city_name = data.get("name", city)
        country = data.get("sys", {}).get("country")

        summary = (
            f"OpenWeather current weather for {city_name}"
            f"{', ' + country if country else ''}: "
            f"{condition}, {temperature}°C, feels like {feels_like}°C, "
            f"humidity {humidity}%, wind speed {wind_speed} m/s."
        )

        return {
            "source": "OpenWeatherMap API",
            "success": True,
            "weather_alert": weather_alert,
            "api_location_used": city_name,
            "country": country,
            "month_requested": month,
            "dates_requested": dates,
            "summary": summary,
            "condition": condition,
            "temperature_c": temperature,
            "feelslike_c": feels_like,
            "humidity": humidity,
            "pressure": pressure,
            "wind_speed_mps": wind_speed,
            "cloudiness_percent": cloudiness,
            "rain_1h_mm": rain_1h,
            "rain_3h_mm": rain_3h,
            "snow_1h_mm": snow_1h,
            "snow_3h_mm": snow_3h,
            "risk_level": risk_level,
            "risks": risks,
            "avoid": avoid,
            "recommend": recommend
        }

    except Exception as e:
        return {
            "source": "openweather_api_exception",
            "success": False,
            "weather_alert": False,
            "api_location_used": city,
            "summary": f"OpenWeather API call failed due to error: {str(e)}",
            "risk_level": "Unavailable",
            "risks": ["OpenWeather API exception"],
            "avoid": [],
            "recommend": ["Check internet connection, SSL certificate setup, API key, and city name."]
        }