import requests


def get_coordinates(city_name: str):
    """Turn a city name into (latitude, longitude, display_name)."""
    url = "https://" + "geocoding-api." + "open-meteo.com" + "/v1/search"
    params = {"name": city_name, "count": 1, "language": "en", "format": "json"}

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    if not data.get("results"):
        return None

    result = data["results"][0]
    display_name = f"{result['name']}, {result.get('country', '')}"
    return result["latitude"], result["longitude"], display_name


def get_weather(lat: float, lon: float):
    """Fetch current weather and 10-day forecast for the given coordinates."""
    url = "https://" + "api." + "open-meteo.com" + "/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "forecast_days": 10,
        "timezone": "auto",
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    current = data["current"]
    daily = data["daily"]

    return {
        "temperature": current["temperature_2m"],
        "humidity": current["relative_humidity_2m"],
        "wind_speed": current["wind_speed_10m"],
        "daily": {
            "date": daily["time"],
            "Max Temp (°C)": daily["temperature_2m_max"],
            "Min Temp (°C)": daily["temperature_2m_min"],
            "Rain Chance (%)": daily["precipitation_probability_max"],
        },
    }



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

