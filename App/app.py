import streamlit as st
import pandas as pd
import requests

API_URL = "https://backend-667397382920.europe-west6.run.app/get-history"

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
    font-size: 48px;
    font-weight: 800;
    color: #7ee787 !important;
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
    box-shadow: 0 6px 20px rgba(0,0,0,0.25);
    border: 1px solid #30363d;
}

.metric-title {
    font-size: 15px;
    color: #c9d1d9;
}

.metric-value {
    font-size: 34px;
    font-weight: 800;
    color: #7ee787;
}

.alert-good {
    background: #132d1f;
    color: #7ee787;
    padding: 16px;
    border-radius: 16px;
    font-weight: 600;
}

.alert-warning {
    background: #332b12;
    color: #f2cc60;
    padding: 16px;
    border-radius: 16px;
    font-weight: 600;
}

.alert-danger {
    background: #3d1518;
    color: #ff7b72;
    padding: 16px;
    border-radius: 16px;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)

st.markdown(
    '<h1 class="main-title">🌱 tlalli-M5Stack Plant Monitor System</h1>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Indoor environment monitoring for healthier plants</p>',
    unsafe_allow_html=True
)

limit = st.sidebar.slider(
    "Records to load",
    10,
    300,
    100
)

@st.cache_data(ttl=30)
def load_data(limit):

    response = requests.get(
        API_URL,
        params={"limit": limit}
    )

    if response.status_code != 200:
        st.error("Backend error")
        st.code(response.text)
        return pd.DataFrame()

    result = response.json()

    if result["status"] != "success":
        st.error(result.get("message", "Unknown backend error"))
        return pd.DataFrame()

    return pd.DataFrame(result["data"])

df = load_data(limit)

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

# SOLO últimos datos recientes para gráficas bonitas
df = df.tail(100)

latest = df.iloc[-1]

temperature = latest.get("indoor_t", 0)
humidity = latest.get("indoor_h", 0)
air_quality = latest.get("air_quality", 0)
detection = latest.get("detection", False)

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
        <div class="metric-title">💧 Indoor humidity</div>
        <div class="metric-value">{humidity} %</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="card">
        <div class="metric-title">🌫 Air quality / TVOC</div>
        <div class="metric-value">{air_quality}</div>
    </div>
    """, unsafe_allow_html=True)

with col4:

    motion_text = "Detected" if detection else "No motion"

    st.markdown(f"""
    <div class="card">
        <div class="metric-title">🚶 Presence</div>
        <div class="metric-value">{motion_text}</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

if humidity < 40:

    st.markdown(
        '<div class="alert-danger">⚠️ Humidity is low. Plants may need attention.</div>',
        unsafe_allow_html=True
    )

elif humidity > 70:

    st.markdown(
        '<div class="alert-warning">💧 Humidity is high. Avoid overwatering.</div>',
        unsafe_allow_html=True
    )

else:

    st.markdown(
        '<div class="alert-good">✅ Indoor humidity looks good.</div>',
        unsafe_allow_html=True
    )

st.divider()

chart_df = df.set_index("timestamp")

left, right = st.columns([2, 1])

with left:

    st.subheader("📈 Indoor temperature history")

    st.line_chart(
        chart_df["indoor_t"],
        height=320,
        use_container_width=True
    )

with right:

    st.subheader("🌿 Plant recommendation")

    if humidity < 40 and temperature > 24:

        recommendation = "Water soon"
        reason = "Warm and dry indoor conditions."

    elif humidity > 70:

        recommendation = "Do not water"
        reason = "Humidity is already high."

    else:

        recommendation = "No watering needed"
        reason = "Current conditions are stable."

    st.markdown(f"""
    <div class="card">
        <div class="metric-title">Recommendation</div>
        <div class="metric-value">{recommendation}</div>
        <p>{reason}</p>
    </div>
    """, unsafe_allow_html=True)

col_hum, col_air = st.columns(2)

with col_hum:

    st.subheader("💧 Humidity history")

    st.line_chart(
        chart_df["indoor_h"],
        height=300,
        use_container_width=True
    )

with col_air:

    st.subheader("🌫 Air quality history")

    st.line_chart(
        chart_df["air_quality"],
        height=300,
        use_container_width=True
    )

with st.expander("📋 View raw BigQuery data"):

    st.dataframe(
        df,
        use_container_width=True
    )