import streamlit as st
from streamlit_searchbox import st_searchbox

import helper

st.set_page_config(page_title="Weather App", page_icon="🌤️")

# Initialize session state for active city and recent history
if "active_city" not in st.session_state:
    st.session_state.active_city = None
if "history" not in st.session_state:
    st.session_state.history = []

# Sidebar Settings
st.sidebar.header("⚙️ Settings")
unit = st.sidebar.radio("Temperature Unit", ["°C", "°F"], horizontal=True)

st.title("🌤️ Live Weather App")

# Type-as-you-go search bar
searched_city = st_searchbox(
    helper.search_cities,
    placeholder="🔍 Start typing a city name (e.g., Kolkata)...",
    key="city_searchbox",
)

# Update active city and history when a new city is picked from searchbox
if searched_city:
    st.session_state.active_city = searched_city
    # Remove duplicate if already in history, then add to the top (keep last 5)
    st.session_state.history = [
        c for c in st.session_state.history if c["label"] != searched_city["label"]
    ]
    st.session_state.history.insert(0, searched_city)
    st.session_state.history = st.session_state.history[:5]

# Sidebar Recent Searches
if st.session_state.history:
    st.sidebar.divider()
    st.sidebar.subheader("🕒 Recent Searches")
    for idx, past_city in enumerate(st.session_state.history):
        if st.sidebar.button(past_city["label"], key=f"hist_{idx}", use_container_width=True):
            st.session_state.active_city = past_city

    if st.sidebar.button("Clear History", type="secondary", use_container_width=True):
        st.session_state.history = []
        st.rerun()

# Render Weather Dashboard for the active city
active_city = st.session_state.active_city

if active_city:
    weather = helper.get_weather(active_city["lat"], active_city["lon"], unit=unit)

    st.subheader(f"{active_city['label']} — {weather['condition']}")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Temperature", f"{weather['temperature']} {weather['temp_unit']}")
    col2.metric("Humidity", f"{weather['humidity']}%")
    col3.metric("Wind Speed", f"{weather['wind_speed']} {weather['wind_unit']}")
    col4.metric("Rain Chance", f"{weather['daily']['Rain Chance (%)'][0]}%")

    st.divider()
    st.subheader("📅 10-Day Forecast Overview")
    st.dataframe(weather["daily"], use_container_width=True, hide_index=True)

    st.subheader("📈 10-Day Temperature Trend")
    st.line_chart(
        weather["daily"],
        x="date",
        y=[weather["max_col"], weather["min_col"]],
    )

    st.subheader("🌧️ 10-Day Rain Probability")
    st.bar_chart(
        weather["daily"],
        x="date",
        y="Rain Chance (%)",
    )

    st.divider()
    st.subheader("📍 Location")
    st.map({"lat": [active_city["lat"]], "lon": [active_city["lon"]]}, zoom=10)
