import requests

WEATHER_CODES = {
    0: "Clear Sky ☀️",
    1: "Mainly Clear 🌤️",
    2: "Partly Cloudy ⛅",
    3: "Overcast ☁️",
    45: "Foggy 🌫️",
    48: "Depositing Rime Fog 🌫️",
    51: "Light Drizzle 🌦️",
    53: "Moderate Drizzle 🌦️",
    55: "Dense Drizzle 🌧️",
    61: "Slight Rain 🌧️",
    63: "Moderate Rain 🌧️",
    65: "Heavy Rain 🌧️",
    71: "Slight Snow 🌨️",
    73: "Moderate Snow 🌨️",
    75: "Heavy Snow ❄️",
    80: "Slight Rain Showers 🌦️",
    81: "Moderate Rain Showers 🌧️",
    82: "Violent Rain Showers ⛈️",
    95: "Thunderstorm ⛈️",
    96: "Thunderstorm with Hail ⛈️",
    99: "Severe Thunderstorm with Hail ⛈️",
}

def describe_weather(code: int) -> str:
    """Convert Open-Meteo WMO weather code into a readable description + emoji."""
    return WEATHER_CODES.get(code, "Unknown Condition 🌡️")

def search_cities(searchterm: str):
    """Return list of (label, city_dict) tuples for live autocomplete."""
    if not searchterm or len(searchterm.strip()) < 2:
        return []

    url = "https://" + "geocoding-api." + "open-meteo.com" + "/v1/search"
    params = {"name": searchterm.strip(), "count": 5, "language": "en", "format": "json"}

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    results = response.json().get("results", [])

    suggestions = []
    for r in results:
        parts = [r["name"], r.get("admin1"), r.get("country")]
        label = ", ".join(p for p in parts if p)
        city_data = {
            "label": label,
            "lat": r["latitude"],
            "lon": r["longitude"],
        }
        suggestions.append((label, city_data))

    return suggestions

def get_weather(lat: float, lon: float, unit: str = "°C"):
    """Fetch current weather, conditions, and 10-day forecast in °C or °F."""
    is_fahrenheit = unit == "°F"
    temp_unit = "fahrenheit" if is_fahrenheit else "celsius"
    wind_unit = "mph" if is_fahrenheit else "kmh"
    wind_label = "mph" if is_fahrenheit else "km/h"

    url = "https://" + "api." + "open-meteo.com" + "/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "forecast_days": 10,
        "temperature_unit": temp_unit,
        "wind_speed_unit": wind_unit,
        "timezone": "auto",
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    current = data["current"]
    daily = data["daily"]
    max_col = f"Max Temp ({unit})"
    min_col = f"Min Temp ({unit})"

    return {
        "temperature": current["temperature_2m"],
        "humidity": current["relative_humidity_2m"],
        "wind_speed": current["wind_speed_10m"],
        "wind_unit": wind_label,
        "temp_unit": unit,
        "max_col": max_col,
        "min_col": min_col,
        "condition": describe_weather(current["weather_code"]),
        "daily": {
            "date": daily["time"],
            "Condition": [describe_weather(c) for c in daily["weather_code"]],
            max_col: daily["temperature_2m_max"],
            min_col: daily["temperature_2m_min"],
            "Rain Chance (%)": daily["precipitation_probability_max"],
        },
    }

