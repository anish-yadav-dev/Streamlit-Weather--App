import streamlit as st

import helper

st.set_page_config(page_title="Weather App", page_icon="🌤️")

st.title("🌤️ Live Weather App")
city = st.text_input("Enter a city name", value="Kolkata")

if city:
    coords = helper.get_coordinates(city)
    if not coords:
        st.error("City not found. Try another spelling!")
    else:
        lat, lon, display_name = coords
        weather = helper.get_weather(lat, lon)

        st.subheader(display_name)
        col1, col2, col3 = st.columns(3)
        col1.metric("Temperature", f"{weather['temperature']} °C")
        col2.metric("Humidity", f"{weather['humidity']}%")
        col3.metric("Wind Speed", f"{weather['wind_speed']} km/h")

        # Map Display
        st.divider()
        st.subheader("📍 Location")
        st.map({"lat": [lat], "lon": [lon]}, zoom=10)