import streamlit as st #create interfaz web
import pandas as pd #manage dataframes and data manipulation
import requests #make API calls 
import base64 # handle base64 encoding for images and audio to display in the app
from pathlib import Path # handle image paths
import plotly.graph_objects as go # create interactive charts

#Endpoints url's
HISTORY_URL = "https://backend-667397382920.europe-west6.run.app/get-history"
WEATHER_URL = "https://backend-667397382920.europe-west6.run.app/weather"
FORECAST_URL = "https://backend-667397382920.europe-west6.run.app/forecast"
RECOMMENDATION_URL = "https://backend-667397382920.europe-west6.run.app/recommendation"
ASK_DATA_URL = "https://backend-667397382920.europe-west6.run.app/ask-data"
TLALLI_VOICE_URL = "https://backend-667397382920.europe-west6.run.app/announcement"
PLANT_ADVICE_URL = "https://backend-667397382920.europe-west6.run.app/plant-advice"


st.set_page_config( #Configure Streamlit page
    page_title="tlalli-M5stack",
    page_icon="🌱",
    layout="wide"
)

#Define custom CSS styles for the dashboard
st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(circle at top left, rgba(217,70,168,0.18), transparent 28%),
        radial-gradient(circle at top right, rgba(34,197,94,0.12), transparent 24%),
        #000000;
}

[data-testid="stAppViewContainer"] {
    background: transparent;
}

[data-testid="stHeader"] {
    background: rgba(0, 0, 0, 0);
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1280px;
}

h1, h2, h3, p, label, span {
    color: #f5f5f5 !important;
    font-family: 'Inter', 'Segoe UI', sans-serif;
}

.main-title {
    font-size: 46px;
    font-weight: 950;
    color: #f5f5f5 !important;
    margin-bottom: 0;
    letter-spacing: -1.5px;
    line-height: 1.05;
}

.subtitle {
    font-size: 16px;
    color: #d4d4d8 !important;
    margin-top: 8px;
    margin-bottom: 22px;
    max-width: 760px;
    line-height: 1.55;
}

.section-title {
    font-size: 18px;
    font-weight: 800;
    color: #f5f5f5 !important;
    margin-top: 10px;
    margin-bottom: 14px;
}

.card {
    background: linear-gradient(145deg, #f7d8e9, #efc4dc);
    padding: 16px;
    border-radius: 20px;
    box-shadow: 0 16px 36px rgba(255,79,195,0.10);
    border: 1.5px solid rgba(255,79,195,0.70);
    height: 150px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    gap: 4px;
    transition: transform 0.18s ease, box-shadow 0.18s ease;
}

.card:hover {
    transform: translateY(-2px);
    box-shadow: 0 18px 42px rgba(255,79,195,0.16);
}

.recommendation-card {
    background: linear-gradient(145deg, #e7f8ee, #c9f2d8);
    padding: 24px;
    border-radius: 22px;
    border: 1.5px solid rgba(74,222,128,0.85);
    box-shadow: 0 16px 38px rgba(74,222,128,0.13);
}

.metric-card {
    align-items: center;
    text-align: center;
}

.metric-icon {
    width: 26px;
    height: 26px;
    object-fit: contain;
    margin-bottom: 8px;
}

.metric-title {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #4b3f4f !important;
    margin-bottom: 4px;
    text-align: center;
    font-weight: 700;
}

.metric-value {
    font-size: 26px;
    font-weight: 950;
    color: #d946a8 !important;
    text-align: center;
    line-height: 1.05;
}

.small-text {
    font-size: 12px;
    color: #4b3f4f !important;
    margin: 0;
    text-align: center;
    line-height: 1.45;
}

.plant-meta {
    opacity: 0.95;
    font-size: 14px;
    color: #111111 !important;
    text-align: center;
    line-height: 1.55;
}

.plant-meta span {
    color: #111111 !important;
    font-weight: 800;
}

.weather-icon {
    width: 48px;
    height: 48px;
    object-fit: contain;
    margin: 8px auto;
    display: block;
}

.forecast-card {
    text-align: center;
    align-items: center;
    min-height: 200px;
    padding: 14px;
    justify-content: space-evenly;
}

.forecast-card .weather-icon {
    width: 42px;
    height: 42px;
}

.active-forecast {
    border: 1.5px solid rgba(74,222,128,0.95);
    background: linear-gradient(145deg, #e7f8ee, #c9f2d8);
    box-shadow: 0 16px 38px rgba(74,222,128,0.16);
}

.compact-recommendation {
    min-height: 200px;
    padding: 20px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.compact-recommendation .metric-value {
    font-size: 24px;
}

.compact-recommendation p {
    font-size: 13px;
    line-height: 1.55;
}

.voice-card {
    padding: 24px;
    height: auto;
    background: #111111;
    border: 1px solid rgba(255,255,255,0.10);
    box-shadow: 0 14px 34px rgba(0,0,0,0.35);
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
    font-weight: 950;
}

.good {
    color: #15803d !important;
}

.normal {
    color: #111111 !important;
}

.bad {
    color: #b91c1c !important;
}

div[data-testid="stSidebar"] {
    background: rgba(0,0,0,0.92);
    border-right: 1px solid rgba(255,255,255,0.08);
}

div[data-testid="stSidebar"] * {
    color: #f5f5f5 !important;
}

.stButton > button {
    width: 100%;
    background: linear-gradient(135deg, #111111, #191919);
    color: #f5f5f5;
    border: 1px solid rgba(255,255,255,0.14);
    border-radius: 14px;
    padding: 0.65rem 1rem;
    font-weight: 700;
}

.stButton > button:hover {
    border: 1px solid #d946a8;
    color: #d946a8;
    box-shadow: 0 0 18px rgba(217,70,168,0.18);
}

[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 18px;
    padding: 12px;
}

[data-testid="stExpander"] {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 18px;
}

hr {
    border-color: rgba(255,255,255,0.08);
}
</style>
""", unsafe_allow_html=True)

# Title and subtitle
st.markdown(
    '<h1 class="main-title">tlalli-M5stack</h1>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Smart plant care based on indoor conditions, air quality, and outdoor weather.</p>',
    unsafe_allow_html=True
)

#Sidebar controls
limit = st.sidebar.slider("Records to load", 10, 500, 100) 

@st.cache_data(ttl=30)
def load_history(limit): #Load historical sensor data from the backend API with caching for 30 seconds
    response = requests.get(HISTORY_URL, params={"limit": limit}) #request to the backend

    if response.status_code != 200: #Check if the response is successful.If anything but 200, show error message. 
        st.error("Backend error")
        st.code(response.text)
        return pd.DataFrame()

    result = response.json()

    if result.get("status") != "success":
        st.error(result.get("message", "Unknown backend error"))
        return pd.DataFrame()

    return pd.DataFrame(result["data"]) #Return a dataframe with the data from the json response. 

@st.cache_data(ttl=300)  # Cache for 5 minutes
def load_weather():  # Load current weather data

    try:
        response = requests.get(WEATHER_URL,timeout=10)

        response.raise_for_status()
        result = response.json()

        if result.get("status") == "success":
            return result.get("data", {})

        st.warning(result.get("message","Weather service returned an unknown error.")) #warning is a fun

    except requests.exceptions.Timeout:
        st.warning("Weather request timed out.")

    except requests.exceptions.ConnectionError:
        st.warning("Could not connect to weather service.")

    except requests.exceptions.HTTPError as e:
        st.warning(f"Weather HTTP error: {e}")

    except Exception as e:
        st.warning(f"Unexpected weather error: {e}")

    return {}

@st.cache_data(ttl=300)  # Cache forecast data for 5 minutes
def load_forecast():  # Load weather forecast data

    try:
        # Send request to forecast endpoint
        response = requests.get(FORECAST_URL, timeout=10)

        # Raise exception for HTTP errors (404, 500, etc.)
        response.raise_for_status()

        # Convert response to JSON
        result = response.json()

        # Validate backend response
        if result.get("status") == "success":
            return result.get("data", [])

        # Display backend message if available
        st.warning(result.get("message","Forecast service returned an unknown error."))

    # Request took too long
    except requests.exceptions.Timeout:
        st.warning("Forecast request timed out.")

    # Could not connect to backend
    except requests.exceptions.ConnectionError:
        st.warning("Could not connect to forecast service.")

    # HTTP error from server
    except requests.exceptions.HTTPError as e:
        st.warning(f"Forecast HTTP error: {e}")

    # Any other unexpected error
    except Exception as e:
        st.warning(f"Unexpected forecast error: {e}")

    # Return empty list if forecast cannot be loaded
    return []


@st.cache_data(ttl=60)  # Cache recommendation data for 1 minute
def load_recommendation(
    indoor_h,
    outdoor_t,
    wind_speed,
    weather_main,
    forecast_main
):
    # Load smart watering recommendation from backend

    try:
        # Send environmental data to recommendation endpoint
        response = requests.get(
            RECOMMENDATION_URL,
            params={
                "indoor_h": indoor_h,
                "outdoor_t": outdoor_t,
                "wind_speed": wind_speed,
                "weather_main": weather_main,
                "forecast_main": forecast_main
            },
            timeout=10
        )

        # Raise exception for HTTP errors
        response.raise_for_status()

        # Convert response to JSON
        result = response.json()

        # Validate successful backend response
        if result.get("status") == "success":
            return result

        # Display backend error message if available
        st.warning(result.get("message","Recommendation service returned an unknown error."))

    # Request timeout
    except requests.exceptions.Timeout:
        st.warning("Recommendation request timed out.")

    # Could not connect to backend
    except requests.exceptions.ConnectionError:
        st.warning("Could not connect to recommendation service.")

    # HTTP server error
    except requests.exceptions.HTTPError as e:
        st.warning(f"Recommendation HTTP error: {e}")

    # Any unexpected error
    except Exception as e:
        st.warning(f"Unexpected recommendation error: {e}")

    # Fallback response if service fails
    return {
        "recommendation": "TRY LATER",
        "reason": "Recommendation service unavailable."
    }

@st.cache_data(ttl=60)  # Cache plant advice for 1 minute
def load_plant_advice(plant_profile):
    # Load plant-profile recommendation from backend

    try:
        # Send selected plant profile to backend
        response = requests.get(
            PLANT_ADVICE_URL,
            params={"plant_profile": plant_profile},
            timeout=10)

        # Raise exception for HTTP errors
        response.raise_for_status()

        # Convert response to JSON
        result = response.json()

        # Validate successful backend response
        if result.get("status") == "success":
            return result

        # Display backend message if available
        st.warning(
            result.get(
                "message",
                "Plant advice service returned an unknown error."
            )
        )

    # Request timeout
    except requests.exceptions.Timeout:
        st.warning("Plant advice request timed out.")

    # Could not connect to backend
    except requests.exceptions.ConnectionError:
        st.warning("Could not connect to plant advice service.")

    # HTTP server error
    except requests.exceptions.HTTPError as e:
        st.warning(f"Plant advice HTTP error: {e}")

    # Any unexpected error
    except Exception as e:
        st.warning(f"Unexpected plant advice error: {e}")

    # Fallback response if service fails
    return {
        "plant_name": "General plant",
        "watering_frequency": "--",
        "humidity_status": "NO DATA",
        "advice": "Plant profile advice unavailable.",
        "level": "warning"
    }


#Air quality status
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

#Icon functions

#Get weather icon url from openweathermap based on the icon code provided by the backend.
def openweather_icon_url(code):
    code = str(code)
    return f"https://rodrigokamada.github.io/openweathermap/images/{code}_t.png" #use a custom of set icons from github as suggested. 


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


def vertical_space(height):
    st.markdown(f"<div style='height:{height}px'></div>", unsafe_allow_html=True)


#AI and TTS functions
def ask_tlalli(question):
    try:
        response = requests.get(ASK_DATA_URL,params={"question": question})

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


#Style chart 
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
        height=340,
        paper_bgcolor="#000000",
        plot_bgcolor="#050505",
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
            gridcolor="rgba(255,255,255,0.06)",
            zeroline=False,
            color="#c7c7cc"
        )
    )

    st.plotly_chart(fig, use_container_width=True)


#Load data from backend APIs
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

#get the last record to display current conditions and recommendation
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

plant_profile = st.sidebar.selectbox(
    "Plant profile",
    ["general", "succulent", "tropical", "herbs"]
)

plant_advice_result = load_plant_advice(plant_profile)

plant_advice_class = "good"

if plant_advice_result.get("level") == "warning":
    plant_advice_class = "bad"
if recommendation in ["NO WATER", "LESS WATER"]:
    recommendation_class = "bad"
elif recommendation in ["WATER NOW", "WATER MORE"]:
    recommendation_class = "good"
elif recommendation in ["CHECK SOIL", "STABLE", "REGULAR WATER"]:
    recommendation_class = "normal"
else:
    recommendation_class = "normal"


#Dashboard left 

top_left, top_right = st.columns([0.85, 1.15])

with top_left:
    st.markdown('<div class="section-title">Plant care advice</div>', unsafe_allow_html=True)

    plant_html = (
        f'<div class="recommendation-card compact-recommendation">'
        f'<div style="height:10px"></div>'
        f'<div class="metric-value {plant_advice_class}">'
        f'{plant_advice_result.get("humidity_status", "NO DATA")}'
        f'</div>'
        f'<div style="height:16px"></div>'
        f'<div class="small-text" style="font-size:16px; line-height:1.6; color:#111111 !important;">'
        f'{plant_advice_result.get("advice", "No advice available.")}'
        f'</div>'
        f'<div style="height:18px"></div>'
        f'<div class="plant-meta">Plant type: '
        f'<span>{plant_advice_result.get("plant_name", "Plant profile")}</span>'
        f'</div>'
        f'<div class="plant-meta">Watering frequency: '
        f'<span>{plant_advice_result.get("watering_frequency", "--")}</span>'
        f'</div>'
        f'<div class="plant-meta">Current recommendation: '
        f'<span>{recommendation}</span>'
        f'</div>'
        f'</div>'
    )

    st.markdown(plant_html, unsafe_allow_html=True)

    vertical_space(14)

    st.markdown('<div class="section-title">Voice recommendation</div>', unsafe_allow_html=True)

    if st.button(" 🔊 "):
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

    vertical_space(18)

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

vertical_space(18)

#Forcast cards 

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

        st.markdown('<div class="section-title">🌦 5-day weather forecast</div>', unsafe_allow_html=True)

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

        st.markdown('<div class="section-title">🌦 Today\'s 24h forecast</div>', unsafe_allow_html=True)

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


#Historical data

chart_df = df.set_index("timestamp")

left_chart, right_chart = st.columns(2)

with left_chart:
    st.markdown('<div class="section-title">🌡 Indoor temperature</div>', unsafe_allow_html=True)
    temp_chart_df = df[["timestamp", "indoor_t"]].copy()
    smooth_line_chart(temp_chart_df, "timestamp", "indoor_t", "", "°C")

with right_chart:
    st.markdown('<div class="section-title">💧 Indoor humidity</div>', unsafe_allow_html=True)
    humidity_chart_df = df[["timestamp", "indoor_h"]].copy()
    smooth_line_chart(humidity_chart_df, "timestamp", "indoor_h", "", "%")

st.markdown('<div class="section-title">🌫 Air quality / TVOC history</div>', unsafe_allow_html=True)
air_chart_df = df[["timestamp", "air_quality"]].copy()
smooth_line_chart(air_chart_df, "timestamp", "air_quality", "", "TVOC")

with st.expander("📋 View raw BigQuery data"):
    st.dataframe(df, use_container_width=True)

st.divider()


#Chat Ask tlalli

st.markdown('<div class="section-title">💬 Ask tlalli</div>', unsafe_allow_html=True)

question = st.chat_input("Ask about your plant, humidity, temperature, or weather...") #Function from streamlit to create a chat input box. When the user submits a question, it will be stored in the variable "question".

if question:
    with st.chat_message("user"):
        st.write(question)

    answer = ask_tlalli(question)

    with st.chat_message("assistant"):
        st.write(answer)
