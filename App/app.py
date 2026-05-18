import streamlit as st
import pandas as pd
import requests
import base64
from pathlib import Path
import plotly.graph_objects as go

HISTORY_URL = "https://backend-667397382920.europe-west6.run.app/get-history"
WEATHER_URL = "https://backend-667397382920.europe-west6.run.app/weather"
FORECAST_URL = "https://backend-667397382920.europe-west6.run.app/forecast"
RECOMMENDATION_URL = "https://backend-667397382920.europe-west6.run.app/recommendation"
ASK_DATA_URL = "https://backend-667397382920.europe-west6.run.app/ask-data"
TLALLI_VOICE_URL = "https://backend-667397382920.europe-west6.run.app/announcement"
PLANT_ADVICE_URL = "https://backend-667397382920.europe-west6.run.app/plant-advice"

st.markdown("""
<style>
.stApp {
    background: #000000;
}

[data-testid="stAppViewContainer"] {
    background: #000000;
}

[data-testid="stHeader"] {
    background: rgba(0, 0, 0, 0);
}

h1, h2, h3, p, label, span {
    color: #f5f5f5 !important;
}

.main-title {
    font-size: 46px;
    font-weight: 900;
    color: #f5f5f5 !important;
    margin-bottom: 0;
    letter-spacing: -1px;
}

.subtitle {
    font-size: 18px;
    color: #c7c7cc !important;
    margin-top: 0;
}

.card {
    background: #f2cfe3;
    padding: 22px;
    border-radius: 22px;
    box-shadow: 0 0 20px rgba(255,79,195,0.12);
    border: 2px solid #ff4fc3;
    height: 180px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    gap: 6px;
}

.recommendation-card {
    background: #dff5e8;
    padding: 34px;
    border-radius: 28px;
    border: 2px solid #4ade80;
    box-shadow: 0 0 18px rgba(74,222,128,0.14);
}
.metric-card {
    align-items: center;
    text-align: center;
}

.metric-icon {
    width: 30px;
    height: 30px;
    object-fit: contain;
    margin-bottom: 10px;
}

.metric-title {
    font-size: 14px;
    color: #4b3f4f !important;
    margin-bottom: 6px;
    text-align: center;
}

.metric-value {
    font-size: 34px;
    font-weight: 900;
    color: #d946a8 !important;
    text-align: center;
}

.small-text {
    font-size: 14px;
    color: #4b3f4f !important;
    margin: 0;
    text-align: center;
}

.weather-icon {
    width: 46px;
    height: 46px;
    object-fit: contain;
    margin: 8px auto;
    display: block;
}

.forecast-card {
    text-align: center;
    align-items: center;
    min-height: 250px;
    padding: 18px;
    justify-content: space-evenly;
}

.forecast-card .weather-icon {
    width: 48px;
    height: 48px;
}

.active-forecast {
    border: 2px solid #22c55e;
    background: #dff5e8;
    box-shadow: 0 0 20px rgba(34,197,94,0.18);
}

.compact-recommendation {
    min-height: 120px;
    padding: 18px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.compact-recommendation .metric-value {
    font-size: 28px;
}

.compact-recommendation p {
    font-size: 14px;
    line-height: 1.5;
}

.voice-card {
    padding: 22px;
    height: auto;
    background: #111111;
    border: 1px solid rgba(255,255,255,0.08);
}

.voice-card .small-text {
    color: #f5f5f5 !important;
}

.recommendation-title {
    font-size: 18px;
    color: #f5f5f5 !important;
}

.metric-pink {
    color: #d946a8 !important;
    font-weight: 900;
}

.good {
    color: #16a34a !important;
}

.normal {
    color: #4b3f4f !important;
}

.bad {
    color: #dc2626 !important;
}

div[data-testid="stSidebar"] {
    background: #000000;
    border-right: 1px solid rgba(255,255,255,0.06);
}

div[data-testid="stSidebar"] * {
    color: #f5f5f5 !important;
}

.stButton > button {
    background: #111111;
    color: #f5f5f5;
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 10px;
}

.stButton > button:hover {
    border: 1px solid #d946a8;
    color: #d946a8;
}

hr {
    border-color: rgba(255,255,255,0.08);
}
</style>
""", unsafe_allow_html=True)

st.markdown(
    '<h1 class="main-title">  tlalli-M5stack </h1>',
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


@st.cache_data(ttl=60)
def load_recommendation(indoor_h, outdoor_t, wind_speed, weather_main, forecast_main):
    try:
        response = requests.get(
            RECOMMENDATION_URL,
            params={
                "indoor_h": indoor_h,
                "outdoor_t": outdoor_t,
                "wind_speed": wind_speed,
                "weather_main": weather_main,
                "forecast_main": forecast_main
            }
        )

        result = response.json()

        if result.get("status") == "success":
            return result

    except:
        pass

    return {
        "recommendation": "TRY LATER",
        "reason": "Recommendation service unavailable."
    }

@st.cache_data(ttl=60)
def load_plant_advice(plant_profile):
    try:
        response = requests.get(
            PLANT_ADVICE_URL,
            params={"plant_profile": plant_profile}
        )

        result = response.json()

        if result.get("status") == "success":
            return result

    except:
        pass

    return {
        "plant_name": "General plant",
        "watering_frequency": "--",
        "humidity_status": "NO DATA",
        "advice": "Plant profile advice unavailable.",
        "level": "warning"
    }

def air_status(value):
    try:
        value = float(value)
    except:
        return "NO DATA"

    if value < 65:
        return "GOOD"
    elif value < 220:
        return "OK"
    elif value < 660:
        return "BAD"
    else:
        return "VERY BAD"


def air_quality_class(status):
    status = str(status).strip().upper()

    if "GOOD" in status:
        return "good"
    elif status in ["OK", "NORMAL", "REGULAR"]:
        return "normal"
    elif "BAD" in status or "POOR" in status or "DANGER" in status or "UNHEALTHY" in status:
        return "bad"
    else:
        return "normal"
    

def openweather_icon_url(code):
    code = str(code)
    return f"https://rodrigokamada.github.io/openweathermap/images/{code}_t.png"


def icon_img(code, size=42):
    return (
        f'<img src="{openweather_icon_url(code)}" '
        f'width="{size}" class="weather-icon" />'
    )


def local_icon_img(filename, size=30):
    image_path = Path("images") / filename

    if not image_path.exists():
        return ""

    encoded = base64.b64encode(image_path.read_bytes()).decode()

    return (
        f'<img src="data:image/png;base64,{encoded}" '
        f'width="{size}" class="metric-icon" />'
    )


def metric_card(icon_html, title, value, extra="", pink=False):
    value_class = "metric-value metric-pink" if pink else "metric-value"

    return (
        f'<div class="card metric-card">'
        f'{icon_html}'
        f'<div class="metric-title">{title}</div>'
        f'<div class="{value_class}">{value}</div>'
        f'{extra}'
        f'</div>'
    )


def forecast_card(date_text, icon_html, temp, desc, extra="", active=False):
    active_class = "active-forecast" if active else ""

    return (
        f'<div class="card forecast-card {active_class}">'
        f'<div class="metric-title">{date_text}</div>'
        f'{icon_html}'
        f'<div class="metric-value metric-pink">{temp}</div>'
        f'{extra}'
        f'<p class="small-text">{desc}</p>'
        f'</div>'
    )


# LLM functions 
def ask_tlalli(question):
    try:
        response = requests.get(
            ASK_DATA_URL,
            params={"question": question}
        )

        result = response.json()

        if result.get("status") == "success":
            return result.get("answer", "No answer available.")

        message = str(result.get("message", "Unknown error."))

        if "429" in message or "RESOURCE_EXHAUSTED" in message or "quota" in message:
            return "tlalli AI reached its daily request limit. Please try again later."

        if "503" in message or "UNAVAILABLE" in message:
            return "tlalli AI is busy right now. Please try again in a moment."

        return "tlalli AI could not answer right now. Please try again later."

    except:
        return "Could not connect to tlalli AI."

#TTS load function 
def load_tlalli_voice():
    try:
        response = requests.get(
            TLALLI_VOICE_URL,
            timeout=25
        )

        result = response.json()

        if result.get("status") == "success":
            return result

        message = str(result.get("message", "Voice announcement unavailable."))

        if "429" in message or "RESOURCE_EXHAUSTED" in message or "quota" in message:
            message = "tlalli voice reached its daily request limit. Please try again later."

        if "503" in message or "UNAVAILABLE" in message:
            message = "tlalli voice is busy right now. Please try again in a moment."

        if "503" in message or "UNAVAILABLE" in message:
            message = "tlalli voice is busy right now. Please try again in a moment."

        return {
            "message": message,
            "audio_base64": None
        }

    except requests.exceptions.Timeout:
        return {
            "message": "tlalli voice is taking too long. Please try again in a moment.",
            "audio_base64": None
        }

    except:
        return {
            "message": "Could not connect to tlalli voice service.",
            "audio_base64": None
        }

def clean_message(message):
    return (
        str(message)
        .replace("```html", "")
        .replace("```", "")
        .replace('<div class="small-text">', "")
        .replace("<div>", "")
        .replace("</div>", "")
        .replace("<p>", "")
        .replace("</p>", "")
        .strip()
    )

#Graphics 

def smooth_line_chart(data, x_col, y_col, title, y_title):
    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=data[x_col],
            y=data[y_col],
            mode="lines",
            line=dict(
                color="#16a34a",
                width=3,
                shape="spline",
                smoothing=1.3
            ),
            fill="tozeroy",
            fillcolor="rgba(22,163,74,0.12)",
            hovertemplate="%{y}<extra></extra>"
        )
    )

    fig.update_layout(
        title=title,
        height=320,
        paper_bgcolor="#000000",
        plot_bgcolor="#000000",
        font=dict(color="#f5f5f5"),
        margin=dict(l=20, r=20, t=55, b=20),
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            color="#c7c7cc"
        ),
        yaxis=dict(
            title=y_title,
            showgrid=True,
            gridcolor="rgba(255,255,255,0.04)",
            zeroline=False,
            color="#c7c7cc"
        )
    )

    st.plotly_chart(fig, use_container_width=True)

#Load data    

df = load_history(limit)
weather = load_weather()
forecast = load_forecast()

if df.empty:
    st.warning("df is empty. No data to display.")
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

wind_speed = weather.get("wind_speed", weather.get("speed", 0))

rec_result = load_recommendation(
    humidity,
    outdoor_temp,
    wind_speed,
    weather_main,
    forecast_main
)

recommendation = rec_result.get("recommendation", "NO DATA")
reason = rec_result.get("reason", "No reason available.")

#
plant_profile = st.sidebar.selectbox(
    "Plant profile",
    ["general", "succulent", "tropical", "herbs"]
)

plant_advice_result = load_plant_advice(plant_profile)

plant_advice_class = "good"

if plant_advice_result.get("level") == "warning":
    plant_advice_class = "bad"

#
if recommendation in ["NO WATER", "LESS WATER"]:
    recommendation_class = "bad"
elif recommendation in ["WATER NOW", "WATER MORE"]:
    recommendation_class = "good"
elif recommendation in ["CHECK SOIL", "STABLE", "REGULAR WATER"]:
    recommendation_class = "normal"
else:
    recommendation_class = "normal"


top_left, top_right = st.columns([0.85, 1.15])

with top_left:


    plant_html = (
        f'<div class="recommendation-card compact-recommendation">'
        
        f'<div class="metric-title">'
        f'</div>'

        f'<div style="height:10px"></div>'

        f'<div class="metric-value {plant_advice_class}">'
        f'{plant_advice_result.get("humidity_status", "NO DATA")}'
        f'</div>'

        f'<div style="height:16px"></div>'

        f'<div class="small-text" '
        f'style="font-size:16px; line-height:1.6;">'
        f'{plant_advice_result.get("advice", "No advice available.")}'
        f'</div>'

        f'<div style="height:18px"></div>'

        f'<div class="small-text" '
        f'style="opacity:0.8; font-size:14px;">'
        f'Plant type: '
        f'</span>'
        f'{plant_advice_result.get("plant_name", "Plant profile")}'
        f'</span>'
        f'</div>'

        f'<div class="small-text" '
        f'style="opacity:0.8; font-size:14px;">'
        f'Watering frequency: '
        f'</span>'
        f'{plant_advice_result.get("watering_frequency", "--")}'
        f'</span>'
        f'</div>'

        f'<div class="small-text" '
        f'style="opacity:0.8; font-size:14px;">'
        f'Current recommendation: '
        f'</span>'
        f'{recommendation}'
        f'</span>'
        f'</div>'

        f'</div>'
    )
    st.markdown(plant_html, unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    st.subheader("🔊")

    if st.button("Play tlalli's voice"):

        voice_result = load_tlalli_voice()

        voice_message = clean_message(
            voice_result.get(
                "message",
                "Sorry, try again later."
            )
        )

        voice_html = (
            f'<div class="recommendation-card voice-card">'
            f'<div class="small-text">{voice_message}</div>'
            f'</div>'
        )

        st.markdown(voice_html, unsafe_allow_html=True)

        audio_base64 = voice_result.get("audio_base64")

        if audio_base64:
            audio_bytes = base64.b64decode(audio_base64)
            st.audio(audio_bytes, format="audio/mp3")

with top_right:
    metric_row_1_col_1, metric_row_1_col_2 = st.columns(2)

    with metric_row_1_col_1:
        st.markdown(
            metric_card(
                local_icon_img("thermometer(1).png", 30),
                "Indoor temperature",
                str(temperature) + " °C"
            ),
            unsafe_allow_html=True
        )

    with metric_row_1_col_2:
        st.markdown(
            metric_card(
                local_icon_img("humidity.png", 30),
                "Indoor humidity",
                str(humidity) + " %"
            ),
            unsafe_allow_html=True
        )

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

    metric_row_2_col_1, metric_row_2_col_2 = st.columns(2)

    with metric_row_2_col_1:
        st.markdown(f"""
        <div class="card metric-card">
            {local_icon_img("carbon-dioxide.png", 30)}
            <div class="metric-title">Air quality</div>
            <div class="metric-value {air_quality_class(air_quality_status)}">
                {air_quality_status}
            </div>
            <p class="small-text">TVOC: {air_quality}</p>
        </div>
        """, unsafe_allow_html=True)

    with metric_row_2_col_2:
        st.markdown(
            metric_card(
                icon_img(weather_icon_code, 46),
                "Outside weather",
                str(outdoor_temp) + " °C",
                f'<p class="small-text">{weather_main}</p>'
            ),
            unsafe_allow_html=True
        )

st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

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
                    st.markdown(
                        forecast_card(
                            str(day["date"]),
                            icon_img(day["icon"], 48),
                            str(round(day["temp_max"], 1)) + "°",
                            day["weather"],
                            f'<p class="small-text">{round(day["temp_min"], 1)}° min</p>',
                            active=(i == 0)
                        ),
                        unsafe_allow_html=True
                    )

        st.subheader("🌦 Today's 24h forecast")

        today = forecast_df["date"].min()
        today_forecast = forecast_df[forecast_df["date"] == today].copy()
        today_forecast = today_forecast.head(8)

        if len(today_forecast) > 0:
            today_cols = st.columns(len(today_forecast))

            for col, (_, item) in zip(today_cols, today_forecast.iterrows()):
                icon_code = item.get("weather_icon", item.get("icon", "01d"))
                temp = item.get("temperature", "--")
                desc = item.get("weather_main", item.get("weather_description", "--"))
                hour = item.get("hour", "--")

                with col:
                    st.markdown(
                        forecast_card(
                            hour,
                            icon_img(icon_code, 42),
                            str(round(float(temp), 1)) + "°",
                            desc
                        ),
                        unsafe_allow_html=True
                    )

st.divider()

chart_df = df.set_index("timestamp")

left_chart, right_chart = st.columns(2)

with left_chart:
    st.subheader(" 🌡 Indoor temperature")
    temp_chart_df = df[["timestamp", "indoor_t"]].copy()
    smooth_line_chart(temp_chart_df, "timestamp", "indoor_t", "", "°C")

with right_chart:
    st.subheader("💧 Indoor humidity")
    humidity_chart_df = df[["timestamp", "indoor_h"]].copy()
    smooth_line_chart(humidity_chart_df, "timestamp", "indoor_h", "", "%")

st.subheader("🌫 Air quality / TVOC history")
air_chart_df = df[["timestamp", "air_quality"]].copy()
smooth_line_chart(air_chart_df, "timestamp", "air_quality", "", "TVOC")

with st.expander("📋 View raw BigQuery data"):
    st.dataframe(df, use_container_width=True)

st.divider()

st.subheader("💬 Ask tlalli")

question = st.chat_input(
    "Ask about your plant, humidity, temperature, or weather..."
)

if question:

    with st.chat_message("user"):
        st.write(question)

    answer = ask_tlalli(question)

    with st.chat_message("assistant"):
        st.write(answer)