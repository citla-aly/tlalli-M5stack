import streamlit as st
import pandas as pd
import requests

HISTORY_URL = "https://backend-667397382920.europe-west6.run.app/get-history"
WEATHER_URL = "https://backend-667397382920.europe-west6.run.app/weather"
FORECAST_URL = "https://backend-667397382920.europe-west6.run.app/forecast"

st.set_page_config(
    page_title="tlalli-M5Stack",
    page_icon="🌱",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #0e1117;
}

h1, h2, h3, p, label, span {
    color: #ffffff !important;
}

.main-title {
    font-size: 46px;
    font-weight: 900;
    color: #ff66c4 !important;
    margin-bottom: 0;
}

.subtitle {
    font-size: 18px;
    color: #c9d1d9 !important;
    margin-top: 0;
}

.card {
    background: #161b22;
    padding: 22px;
    border-radius: 22px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.35);
    border: 1px solid #30363d;
    min-height: 135px;
}

.forecast-card {
    text-align: center;
    min-height: 165px;
    padding: 18px;
}

.active-forecast {
    border: 1px solid #ff66c4;
    background: #25101f;
}

.recommendation-card {
    background: linear-gradient(135deg, #25101f 0%, #161b22 70%);
    padding: 34px;
    border-radius: 28px;
    border: 1px solid #ff66c4;
    box-shadow: 0 10px 30px rgba(255,102,196,0.15);
}

.recommendation-title {
    font-size: 18px;
    color: #c9d1d9;
}

.recommendation-value {
    font-size: 48px;
    font-weight: 900;
    margin-top: 6px;
}

.metric-title {
    font-size: 14px;
    color: #c9d1d9;
    margin-bottom: 8px;
}

.metric-value {
    font-size: 34px;
    font-weight: 900;
    color: #00ff88;
}

.metric-pink {
    color: #ff66c4;
}

.good {
    color: #00ff88 !important;
}

.warn {
    color: #ff66c4 !important;
}

.bad {
    color: #ff7b72 !important;
}

div[data-testid="stSidebar"] {
    background: #161b22;
}
</style>
""", unsafe_allow_html=True)

st.markdown(
    '<h1 class="main-title">🌱 tlalli Plant Recommender</h1>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Smart plant care based on indoor conditions, air quality, and outdoor weather.</p>',
    unsafe_allow_html=True
)

limit = st.sidebar.slider("Records to load", 10, 500, 100)


@st.cache_data(ttl=30)
def load_history(limit):
    response = requests.get(HISTORY_URL, params={"limit": limit})

    if response.status_code != 200:
        st.error("Backend error")
        st.code(response.text)
        return pd.DataFrame()

    result = response.json()

    if result.get("status") != "success":
        st.error(result.get("message", "Unknown backend error"))
        return pd.DataFrame()

    return pd.DataFrame(result["data"])


@st.cache_data(ttl=300)
def load_weather():
    try:
        response = requests.get(WEATHER_URL)
        result = response.json()

        if result.get("status") == "success":
            return result.get("data", {})
    except:
        pass

    return {}


@st.cache_data(ttl=300)
def load_forecast():
    try:
        response = requests.get(FORECAST_URL)
        result = response.json()

        if result.get("status") == "success":
            return result.get("data", [])
    except:
        pass

    return []


def air_status(value):
    try:
        value = float(value)
    except:
        return "UNKNOWN"

    if value < 65:
        return "GOOD"
    elif value < 220:
        return "OK"
    elif value < 660:
        return "BAD"
    else:
        return "VERY BAD"


def weather_icon(code):
    code = str(code)

    if code.startswith("01"):
        return "☀️"
    elif code.startswith("02"):
        return "🌤️"
    elif code.startswith("03") or code.startswith("04"):
        return "☁️"
    elif code.startswith("09") or code.startswith("10"):
        return "🌧️"
    elif code.startswith("11"):
        return "⛈️"
    elif code.startswith("13"):
        return "❄️"
    elif code.startswith("50"):
        return "🌫️"
    else:
        return "🌡️"

def openweather_icon_url(code):
    code = str(code)
    return f"https://rodrigokamada.github.io/openweathermap/images/{code}_t.png"


def icon_img(code, size=42):
    return f'<img src="{openweather_icon_url(code)}" width="{size}" style="display:block;margin:auto;" />'


df = load_history(limit)
weather = load_weather()
forecast = load_forecast()

if df.empty:
    st.warning("No data available yet.")
    st.stop()

df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    format="mixed",
    utc=True,
    errors="coerce"
)

df = df.dropna(subset=["timestamp"])
df = df.sort_values("timestamp")
df = df.tail(100)

latest = df.iloc[-1]

temperature = latest.get("indoor_t", 0)
humidity = latest.get("indoor_h", 0)
air_quality = latest.get("air_quality", 0)
air_quality_status = latest.get("air_quality_status", air_status(air_quality))

outdoor_temp = weather.get(
    "outdoor_t",
    weather.get("outdoor_temperature", weather.get("temperature", "--"))
)

weather_main = weather.get("weather_main", weather.get("weather_description", "--"))
weather_icon_code = weather.get("weather_icon", weather.get("icon", "01d"))

forecast_first = forecast[0] if len(forecast) > 0 else {}
forecast_main = forecast_first.get("weather_main", forecast_first.get("weather_description", "--"))

if humidity > 70 or weather_main == "Rain" or forecast_main == "Rain":
    recommendation = "Do not water"
    reason = "Humidity is already high or rain is expected soon."
    recommendation_class = "bad"
elif humidity < 40 or weather_main == "Clear" or forecast_main == "Clear":
    recommendation = "Water plant"
    reason = "Indoor conditions are dry or sunny weather is expected."
    recommendation_class = "good"
else:
    recommendation = "Check soil"
    reason = "Conditions are stable. Check soil moisture before watering."
    recommendation_class = "warn"

st.markdown(f"""
<div class="recommendation-card">
    <div class="recommendation-title">🌿 Plant watering recommendation</div>
    <div class="recommendation-value {recommendation_class}">{recommendation}</div>
    <p>{reason}</p>
</div>
""", unsafe_allow_html=True)

st.write("")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="card">
        <div class="metric-title">🌡 Indoor temperature</div>
        <div class="metric-value">{temperature} °C</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="card">
        <div class="metric-title">🪴 Indoor humidity</div>
        <div class="metric-value">{humidity} %</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="card">
        <div class="metric-title">🌫 Air quality</div>
        <div class="metric-value metric-pink">{air_quality_status}</div>
        <p>TVOC: {air_quality}</p>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="card">
        <div class="metric-title">Outside weather</div>
        {icon_img(weather_icon_code, 46)}
        <div class="metric-value">{outdoor_temp} °C</div>
        <p>{weather_main}</p>
    </div>
    """, unsafe_allow_html=True)

st.write("")

if len(forecast) > 0:
    forecast_df = pd.DataFrame(forecast)

    if not forecast_df.empty and "datetime" in forecast_df.columns:
        forecast_df["datetime"] = pd.to_datetime(
            forecast_df["datetime"],
            errors="coerce"
        )

        forecast_df = forecast_df.dropna(subset=["datetime"])
        forecast_df["date"] = forecast_df["datetime"].dt.date
        forecast_df["hour"] = forecast_df["datetime"].dt.strftime("%H:%M")

        # =========================
        # 5-DAY FORECAST
        # =========================

        st.subheader("🌦 5-day weather forecast")

        daily_rows = []

        for date, group in forecast_df.groupby("date"):
            day_temp_min = group["temperature"].min()
            day_temp_max = group["temperature"].max()

            if "weather_main" in group.columns:
                day_weather = group["weather_main"].mode().iloc[0]
            else:
                day_weather = group["weather_description"].mode().iloc[0]

            if "weather_icon" in group.columns:
                day_icon = group["weather_icon"].mode().iloc[0]
            else:
                day_icon = group["icon"].mode().iloc[0]

            daily_rows.append({
                "date": date,
                "temp_min": day_temp_min,
                "temp_max": day_temp_max,
                "weather": day_weather,
                "icon": day_icon
            })

        daily_rows = daily_rows[:5]

        daily_cols = st.columns(5)

        for i in range(5):
            if i < len(daily_rows):
                day = daily_rows[i]

                with daily_cols[i]:
                    st.markdown(f"""
                    <div class="card forecast-card {'active-forecast' if i == 0 else ''}">
                        <div class="metric-title">{day["date"]}</div>
                        {icon_img(day["icon"], 48)}
                        <div class="metric-value metric-pink">{round(day["temp_max"], 1)}°</div>
                        <p>{round(day["temp_min"], 1)}° min</p>
                        <p>{day["weather"]}</p>
                    </div>
                    """, unsafe_allow_html=True)

        # =========================
        # TODAY 24H FORECAST
        # =========================

        st.subheader("📊 Today's 24h forecast")

        today = forecast_df["date"].min()
        today_forecast = forecast_df[forecast_df["date"] == today].copy()

        today_forecast = today_forecast.head(8)

        today_cols = st.columns(len(today_forecast))

        for col, (_, item) in zip(today_cols, today_forecast.iterrows()):
            icon_code = item.get("weather_icon", item.get("icon", "01d"))
            temp = item.get("temperature", "--")
            desc = item.get("weather_main", item.get("weather_description", "--"))
            hour = item.get("hour", "--")

            with col:
                st.markdown(f"""
                <div class="card forecast-card">
                    <div class="metric-title">{hour}</div>
                    {icon_img(icon_code, 42)}
                    <div class="metric-value metric-pink">{round(float(temp), 1)}°</div>
                    <p>{desc}</p>
                </div>
                """, unsafe_allow_html=True)
st.divider()

chart_df = df.set_index("timestamp")

left_chart, right_chart = st.columns(2)

with left_chart:
    st.subheader("📈 Indoor temperature history")
    st.line_chart(
        chart_df["indoor_t"],
        height=320,
        use_container_width=True
    )

with right_chart:
    st.subheader("💧 Indoor humidity history")
    st.line_chart(
        chart_df["indoor_h"],
        height=320,
        use_container_width=True
    )

st.subheader("🌫 Air quality / TVOC history")
st.line_chart(
    chart_df["air_quality"],
    height=320,
    use_container_width=True
)

with st.expander("📋 View raw BigQuery data"):
    st.dataframe(df, use_container_width=True)