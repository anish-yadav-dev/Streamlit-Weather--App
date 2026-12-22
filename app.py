import streamlit as st
from streamlit_searchbox import st_searchbox

import helper

st.set_page_config(page_title="Weather App", page_icon="🌤️")

st.title("🌤️ Live Weather App")

selected_city = st_searchbox(
    helper.search_cities,
    placeholder="🔍 Start typing a city name (e.g., Kolkata)...",
    key="city_searchbox",
)

if selected_city:
    weather = helper.get_weather(selected_city["lat"], selected_city["lon"])

    st.subheader(f"{selected_city['label']} — {weather['condition']}")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Temperature", f"{weather['temperature']} °C")
    col2.metric("Humidity", f"{weather['humidity']}%")
    col3.metric("Wind Speed", f"{weather['wind_speed']} km/h")
    col4.metric("Rain Chance", f"{weather['daily']['Rain Chance (%)'][0]}%")

    st.divider()
    st.subheader("📅 10-Day Forecast Overview")
    st.dataframe(weather["daily"], use_container_width=True, hide_index=True)

    st.subheader("📈 10-Day Temperature Trend")
    st.line_chart(
        weather["daily"],
        x="date",
        y=["Max Temp (°C)", "Min Temp (°C)"],
    )

    st.subheader("🌧️ 10-Day Rain Probability")
    st.bar_chart(
        weather["daily"],
        x="date",
        y="Rain Chance (%)",
    )

    st.divider()
    st.subheader("📍 Location")
    st.map({"lat": [selected_city["lat"]], "lon": [selected_city["lon"]]}, zoom=10)
