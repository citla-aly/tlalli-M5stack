import streamlit as st
import pandas as pd
import requests
import plotly.express as px

API_URL = "https://backend-667397382920.europe-west6.run.app/get-history"

st.set_page_config(
    page_title="tlalli-M5Stack",
    page_icon="🌱",
    layout="wide"
)


st.markdown("""
<style>           
.h3 {
    color: #111111 !important;
}
.stApp {
    background: linear-gradient(180deg, #f3fff4 0%, #ffffff 45%);
}

.main-title {
    font-size: 48px;
    font-weight: 800;
    color: #1b5e20;
    margin-bottom: 0;
}

.subtitle {
    font-size: 18px;
    color:#111111;
    margin-top: 0;
}

.card {
    background: white;
    padding: 22px;
    border-radius: 22px;
    box-shadow: 0 6px 20px rgba(0,0,0,0.08);
    border: 1px solid #e0f2e9;
}

.metric-title {
    font-size: 15px;
    color: #5f7161;
}

.metric-value {
    font-size: 34px;
    font-weight: 800;
    color: #1b5e20;
}

.alert-good {
    background: #e8f5e9;
    color: #1b5e20;
    padding: 16px;
    border-radius: 16px;
    font-weight: 600;
}

.alert-warning {
    background: #fff8e1;
    color: #8a5a00;
    padding: 16px;
    border-radius: 16px;
    font-weight: 600;
}

.alert-danger {
    background: #ffebee;
    color: #b71c1c;
    padding: 16px;
    border-radius: 16px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-title">🌱 tlalli-M5Stack Plant Monitor System</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Indoor environment monitoring for healthier plants</p>', unsafe_allow_html=True)

limit = st.sidebar.slider("Records to load", 10, 500, 100)

@st.cache_data(ttl=30)
def load_data(limit):
    response = requests.get(API_URL, params={"limit": limit})
    response.raise_for_status()
    result = response.json()

    if result["status"] != "success":
        return pd.DataFrame()

    return pd.DataFrame(result["data"])

df = load_data(limit)

if df.empty:
    st.warning("No data available yet.")
    st.stop()

df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.sort_values("timestamp")

latest = df.iloc[-1]

temperature = latest.get("indoor_t", None)
humidity = latest.get("indoor_h", None)
air_quality = latest.get("air_quality", None)
detection = latest.get("detection", None)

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
    st.markdown('<div class="alert-danger">⚠️ Humidity is low. Plants may need attention.</div>', unsafe_allow_html=True)
elif humidity > 70:
    st.markdown('<div class="alert-warning">💧 Humidity is high. Avoid overwatering.</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="alert-good">✅ Indoor humidity looks good.</div>', unsafe_allow_html=True)

st.divider()

left, right = st.columns([2, 1])

with left:
    st.subheader("📈 Indoor temperature history")
    fig_temp = px.line(
        df,
        x="timestamp",
        y="indoor_t",
        markers=True,
        title=None
    )
    fig_temp.update_layout(
        height=380,
        margin=dict(l=20, r=20, t=20, b=20),
        xaxis_title="Time",
        yaxis_title="Temperature °C"
    )
    st.plotly_chart(fig_temp, use_container_width=True)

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

st.subheader("💧 Humidity history")
fig_hum = px.area(
    df,
    x="timestamp",
    y="indoor_h",
    title=None
)
fig_hum.update_layout(
    height=330,
    margin=dict(l=20, r=20, t=20, b=20),
    xaxis_title="Time",
    yaxis_title="Humidity %"
)
st.plotly_chart(fig_hum, use_container_width=True)

st.subheader("🌫 Air quality history")
fig_air = px.line(
    df,
    x="timestamp",
    y="air_quality",
    markers=True,
    title=None
)
fig_air.update_layout(
    height=330,
    margin=dict(l=20, r=20, t=20, b=20),
    xaxis_title="Time",
    yaxis_title="TVOC"
)
st.plotly_chart(fig_air, use_container_width=True)

with st.expander("📋 View raw BigQuery data"):
    st.dataframe(df, use_container_width=True)