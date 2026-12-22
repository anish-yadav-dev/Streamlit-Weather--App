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

    st.subheader(selected_city["label"])
    col1, col2, col3 = st.columns(3)
    col1.metric("Temperature", f"{weather['temperature']} °C")
    col2.metric("Humidity", f"{weather['humidity']}%")
    col3.metric("Wind Speed", f"{weather['wind_speed']} km/h")

    st.divider()
    st.subheader("📈 10-Day Temperature Forecast")
    st.line_chart(
        weather["daily"],
        x="date",
        y=["Max Temp (°C)", "Min Temp (°C)"],
    )

    st.divider()
    st.subheader("📍 Location")
    st.map({"lat": [selected_city["lat"]], "lon": [selected_city["lon"]]}, zoom=10)
