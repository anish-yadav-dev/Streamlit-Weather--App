from concurrent.futures import ThreadPoolExecutor

import requests
import streamlit as st
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def _create_session() -> requests.Session:
    """Create a persistent HTTP session with connection pooling and automatic retries."""
    session = requests.Session()
    retries = Retry(total=2, backoff_factor=0.3, status_forcelist=[500, 502, 503, 504])
    adapter = HTTPAdapter(max_retries=retries, pool_connections=10, pool_maxsize=10)
    session.mount("https://", adapter)
    return session


# Reuse a single HTTP session across requests to reduce connection overhead
HTTP = _create_session()

# Mapping of Open-Meteo WMO weather codes to human-readable descriptions and emojis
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
    """Convert an Open-Meteo WMO weather code into a readable condition with an emoji."""
    return WEATHER_CODES.get(code, "Unknown Condition 🌡️")


def describe_aqi(aqi: int) -> str:
    """Categorize a US AQI numeric score into a standard health label."""
    if aqi <= 50:
        return "Good 🟢"
    elif aqi <= 100:
        return "Moderate 🟡"
    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups 🟠"
    elif aqi <= 200:
        return "Unhealthy 🔴"
    elif aqi <= 300:
        return "Very Unhealthy 🟣"
    return "Hazardous 🟤"


def describe_uv(uv: float) -> str:
    """Categorize a peak UV index value into a risk level with an emoji."""
    if uv < 3:
        return f"{uv} (Low 🟢)"
    elif uv < 6:
        return f"{uv} (Moderate 🟡)"
    elif uv < 8:
        return f"{uv} (High 🟠)"
    elif uv < 11:
        return f"{uv} (Very High 🔴)"
    return f"{uv} (Extreme 🟣)"


@st.cache_data(ttl=600, show_spinner=False)
def search_cities(searchterm: str) -> list[tuple[str, dict]]:
    """Query Open-Meteo Geocoding API for type-as-you-go city suggestions (cached 10 mins)."""
    if not searchterm or len(searchterm.strip()) < 2:
        return []

    url = "https://" + "geocoding-api." + "open-meteo.com" + "/v1/search"
    params = {"name": searchterm.strip(), "count": 5, "language": "en", "format": "json"}

    try:
        response = HTTP.get(url, params=params, timeout=5)
        response.raise_for_status()
        results = response.json().get("results", [])
    except requests.RequestException:
        return []

    suggestions = []
    for r in results:
        parts = [r["name"], r.get("admin1"), r.get("country")]
        label = ", ".join(p for p in parts if p)
        city_data = {"label": label, "lat": r["latitude"], "lon": r["longitude"]}
        suggestions.append((label, city_data))

    return suggestions


@st.cache_data(ttl=600, show_spinner=False)
def get_weather(lat: float, lon: float, unit: str = "°C") -> dict:
    """Fetch current weather, sun/UV stats, 24-hour hourly, and 10-day forecast (cached 10 mins)."""
    is_fahrenheit = unit == "°F"
    temp_unit = "fahrenheit" if is_fahrenheit else "celsius"
    wind_unit = "mph" if is_fahrenheit else "kmh"
    wind_label = "mph" if is_fahrenheit else "km/h"

    url = "https://" + "api." + "open-meteo.com" + "/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
        "hourly": "temperature_2m,precipitation_probability",
        "daily": (
            "weather_code,temperature_2m_max,temperature_2m_min,"
            "precipitation_probability_max,sunrise,sunset,uv_index_max"
        ),
        "forecast_days": 10,
        "temperature_unit": temp_unit,
        "wind_speed_unit": wind_unit,
        "timezone": "auto",
    }

    response = HTTP.get(url, params=params, timeout=8)
    response.raise_for_status()
    data = response.json()

    current = data["current"]
    hourly = data["hourly"]
    daily = data["daily"]

    max_col = f"Max Temp ({unit})"
    min_col = f"Min Temp ({unit})"
    hourly_temp_col = f"Temp ({unit})"

    return {
        "temperature": current["temperature_2m"],
        "humidity": current["relative_humidity_2m"],
        "wind_speed": current["wind_speed_10m"],
        "wind_unit": wind_label,
        "temp_unit": unit,
        "max_col": max_col,
        "min_col": min_col,
        "hourly_temp_col": hourly_temp_col,
        "condition": describe_weather(current["weather_code"]),
        "sunrise": daily["sunrise"][0].split("T")[1],
        "sunset": daily["sunset"][0].split("T")[1],
        "uv_label": describe_uv(daily["uv_index_max"][0]),
        "hourly": {
            "Time": [t.split("T")[1] for t in hourly["time"][:24]],
            hourly_temp_col: hourly["temperature_2m"][:24],
            "Rain Chance (%)": hourly["precipitation_probability"][:24],
        },
        "daily": {
            "date": daily["time"],
            "Condition": [describe_weather(c) for c in daily["weather_code"]],
            max_col: daily["temperature_2m_max"],
            min_col: daily["temperature_2m_min"],
            "Rain Chance (%)": daily["precipitation_probability_max"],
            "Max UV": daily["uv_index_max"],
        },
    }


@st.cache_data(ttl=600, show_spinner=False)
def get_air_quality(lat: float, lon: float) -> dict:
    """Fetch current US AQI, PM2.5, and PM10 particulate levels (cached 10 mins)."""
    url = "https://" + "air-quality-api." + "open-meteo.com" + "/v1/air-quality"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "us_aqi,pm2_5,pm10",
        "timezone": "auto",
    }

    response = HTTP.get(url, params=params, timeout=8)
    response.raise_for_status()
    current = response.json()["current"]

    aqi = current["us_aqi"]
    return {
        "aqi": aqi,
        "status": describe_aqi(aqi),
        "pm2_5": current["pm2_5"],
        "pm10": current["pm10"],
    }


def get_full_dashboard(lat: float, lon: float, unit: str = "°C") -> tuple[dict, dict]:
    """Fetch weather and air quality data concurrently using worker threads."""
    with ThreadPoolExecutor(max_workers=2) as executor:
        weather_future = executor.submit(get_weather, lat, lon, unit)
        air_future = executor.submit(get_air_quality, lat, lon)
        return weather_future.result(), air_future.result()
