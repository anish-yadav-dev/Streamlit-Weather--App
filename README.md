# 🌤️ Live Weather & Air Quality Dashboard

A fast, interactive weather and air quality dashboard built with **Python**, **Streamlit**, and the **Open-Meteo API** — requiring zero API keys.

## ✨ Features
- **Type-as-You-Go City Search:** Real-time autocomplete dropdown powered by `streamlit-searchbox` and Open-Meteo Geocoding.
- **Current Weather & Sun Metrics:** Live temperature, humidity, wind speed, rain probability, sunrise/sunset times, and peak UV index alerts.
- **Air Quality Monitoring (AQI):** Live US AQI score with color-coded health categories alongside PM2.5 and PM10 particulate readings.
- **24-Hour & 10-Day Forecasts:** Interactive hourly and daily temperature line charts, rain probability bar charts, and a 10-day forecast overview table.
- **Interactive City Map:** Plots any searched location on an interactive map (`st.map`).
- **Session History & Unit Toggle:** Instant switching between **°C / °F** (and `km/h` / `mph`) plus 1-click access to your last 5 searched cities.
- **High-Speed Backend:** Built with `requests.Session` connection pooling, `ThreadPoolExecutor` parallel API requests, and 10-minute smart caching (`@st.cache_data`).

## 🗂️ Project Structure
```text
mega-project-2-weather-app/
├── app.py              # Streamlit frontend UI, charts, and session state management
├── helper.py           # Backend API client, caching, threading, and data formatting
├── requirements.txt    # Deployment dependencies for Streamlit Community Cloud
├── pyproject.toml      # Project metadata and uv configuration
├── uv.lock             # Locked dependency tree
└── README.md           # Project documentation
```

## 🛠️ Tech Stack
- **Frontend:** Streamlit, `streamlit-searchbox`
- **Backend & Concurrency:** Python 3.13+, `requests`, `urllib3`, `concurrent.futures`
- **Package Manager:** `uv`
- **Data Source:** [Open-Meteo Weather & Air Quality APIs](https://open-meteo.com)

## 🚀 Run Locally

### Using `uv` (Recommended)
1. Clone the repository:
   ```bash
   git clone https://github.com
   cd mega-project-2-weather-app
   ```
2. Run the app:
   ```bash
   uv run streamlit run app.py
   ```

### Using `pip`
```bash
pip install -r requirements.txt
streamlit run app.py
```

## 🌐 Live Demo
*(Add your Streamlit Community Cloud URL here once deployed!)*

## 📄 License
Weather and air quality data provided by [Open-Meteo.com](https://open-meteo.com) under the CC BY 4.0 license.
