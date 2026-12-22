import requests
import streamlit as st
from streamlit_searchbox import st_searchbox

import helper

# Configure page metadata and wide layout
st.set_page_config(
    page_title="Weather & AQI Dashboard",
    page_icon="🌤️",
    layout="wide",
)

# Initialize session state variables for active selection and search history
if "active_city" not in st.session_state:
    st.session_state.active_city = None
if "history" not in st.session_state:
    st.session_state.history = []

# --- Sidebar: Settings & Cache Controls ---
st.sidebar.header("⚙️ Settings")
unit = st.sidebar.radio("Temperature Unit", ["°C", "°F"], horizontal=True)

if st.sidebar.button("🔄 Refresh Live Data", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

# --- Main Header & Live City Autocomplete ---
st.title("🌤️ Live Weather & Air Quality")

searched_city = st_searchbox(
    helper.search_cities,
    placeholder="🔍 Start typing a city name (e.g., Kolkata)...",
    key="city_searchbox",
)

# Update active city and maintain a deduplicated list of the last 5 searches
if searched_city:
    st.session_state.active_city = searched_city
    st.session_state.history = [
        c for c in st.session_state.history if c["label"] != searched_city["label"]
    ]
    st.session_state.history.insert(0, searched_city)
    st.session_state.history = st.session_state.history[:5]

# --- Sidebar: Recent Search History ---
if st.session_state.history:
    st.sidebar.divider()
    st.sidebar.subheader("🕒 Recent Searches")
    for idx, past_city in enumerate(st.session_state.history):
        if st.sidebar.button(past_city["label"], key=f"hist_{idx}", use_container_width=True):
            st.session_state.active_city = past_city

    if st.sidebar.button("Clear History", type="secondary", use_container_width=True):
        st.session_state.history = []
        st.rerun()

# --- Main Dashboard Content ---
active_city = st.session_state.active_city

if active_city:
    # Fetch weather and AQI in parallel with graceful error handling
    try:
        with st.spinner("Fetching live weather & air quality..."):
            weather, air = helper.get_full_dashboard(
                active_city["lat"], active_city["lon"], unit=unit
            )
    except requests.RequestException:
        st.error("⚠️ Could not reach the weather service right now. Please try again in a moment.")
        st.stop()

    # 1. Current Weather Metrics
    st.subheader(f"{active_city['label']} — {weather['condition']}")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Temperature", f"{weather['temperature']} {weather['temp_unit']}")
    col2.metric("Humidity", f"{weather['humidity']}%")
    col3.metric("Wind Speed", f"{weather['wind_speed']} {weather['wind_unit']}")
    col4.metric("Rain Chance", f"{weather['daily']['Rain Chance (%)'][0]}%")

    # 2. Sun & UV Index
    st.divider()
    st.subheader("☀️ Sun & UV Index")
    sun1, sun2, sun3 = st.columns(3)
    sun1.metric("Sunrise", f"🌅 {weather['sunrise']}")
    sun2.metric("Sunset", f"🌇 {weather['sunset']}")
    sun3.metric("Peak UV Index", weather["uv_label"])

    # 3. Air Quality Metrics
    st.divider()
    st.subheader(f"💨 Air Quality — {air['status']}")
    aq1, aq2, aq3 = st.columns(3)
    aq1.metric("US AQI", air["aqi"])
    aq2.metric("PM2.5", f"{air['pm2_5']} µg/m³")
    aq3.metric("PM10", f"{air['pm10']} µg/m³")

    # 4. Forecast Tabs (24-Hour vs. 10-Day)
    st.divider()
    tab_hourly, tab_daily = st.tabs(["⏰ 24-Hour Forecast", "📅 10-Day Forecast"])

    with tab_hourly:
        st.write("**Hourly Temperature**")
        st.line_chart(weather["hourly"], x="Time", y=weather["hourly_temp_col"])
        st.write("**Hourly Rain Probability**")
        st.bar_chart(weather["hourly"], x="Time", y="Rain Chance (%)")

    with tab_daily:
        st.dataframe(weather["daily"], use_container_width=True, hide_index=True)
        st.write("**Daily Highs & Lows**")
        st.line_chart(weather["daily"], x="date", y=[weather["max_col"], weather["min_col"]])
        st.write("**Daily Rain Probability**")
        st.bar_chart(weather["daily"], x="date", y="Rain Chance (%)")

    # 5. Interactive City Location Map
    st.divider()
    st.subheader("📍 Location")
    st.map({"lat": [active_city["lat"]], "lon": [active_city["lon"]]}, zoom=10)
