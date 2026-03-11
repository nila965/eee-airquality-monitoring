import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import time

# -----------------------------
# CONFIGURATION
# -----------------------------

CHANNEL_ID = "3249730"
READ_API_KEY = "0FOFSZWURH2TCIS1"

THINGSPEAK_URL = f"https://api.thingspeak.com/channels/{CHANNEL_ID}/feeds.json?api_key={READ_API_KEY}&results=50"


# -----------------------------
# PAGE SETTINGS
# -----------------------------

st.set_page_config(
    page_title="Air Pollution Monitoring",
    layout="wide",
    page_icon="🌍"
)

st.title("🌍 IoT Air Pollution Monitoring Dashboard")


# -----------------------------
# DATA FETCH FUNCTION
# -----------------------------

@st.cache_data(ttl=15)
def get_data():
    
    response = requests.get(THINGSPEAK_URL)
    data = response.json()

    feeds = data["feeds"]

    df = pd.DataFrame(feeds)

    df["created_at"] = pd.to_datetime(df["created_at"])

    df["temperature"] = df["field1"].astype(float)
    df["humidity"] = df["field2"].astype(float)
    df["gas"] = df["field3"].astype(float)
    df["pm25"] = df["field4"].astype(float)
    df["pm10"] = df["field5"].astype(float)
    df["gas_status"] = df["field6"].astype(int)
    df["pm_status"] = df["field7"].astype(int)

    return df


df = get_data()

latest = df.iloc[-1]


# -----------------------------
# STATUS FUNCTIONS
# -----------------------------

def gas_condition(value):

    if value == 0:
        return "🟢 Safe"
    else:
        return "🔴 Dangerous"


def pm_condition(value):

    if value == 0:
        return "🟢 Good"
    else:
        return "🔴 Hazardous"


# -----------------------------
# LIVE METRICS
# -----------------------------

st.subheader("Live Sensor Values")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Temperature (°C)",
    f"{latest['temperature']:.1f}"
)

col2.metric(
    "Humidity (%)",
    f"{latest['humidity']:.1f}"
)

col3.metric(
    "Gas Level",
    int(latest["gas"])
)

col4.metric(
    "PM2.5",
    f"{latest['pm25']:.1f}"
)


# -----------------------------
# AIR QUALITY STATUS
# -----------------------------

st.subheader("Air Quality Status")

col5, col6 = st.columns(2)

col5.markdown(f"### Gas Status: {gas_condition(latest['gas_status'])}")
col6.markdown(f"### PM Status: {pm_condition(latest['pm_status'])}")


# -----------------------------
# CHARTS
# -----------------------------

st.subheader("Sensor Trends")

fig1 = px.line(
    df,
    x="created_at",
    y="temperature",
    title="Temperature Trend"
)

fig2 = px.line(
    df,
    x="created_at",
    y="humidity",
    title="Humidity Trend"
)

fig3 = px.line(
    df,
    x="created_at",
    y="gas",
    title="Gas Sensor Trend"
)

fig4 = px.line(
    df,
    x="created_at",
    y="pm25",
    title="PM2.5 Trend"
)

st.plotly_chart(fig1, use_container_width=True)
st.plotly_chart(fig2, use_container_width=True)
st.plotly_chart(fig3, use_container_width=True)
st.plotly_chart(fig4, use_container_width=True)


# -----------------------------
# DATA TABLE
# -----------------------------

st.subheader("Raw Sensor Data")

st.dataframe(df.tail(10))


# -----------------------------
# AUTO REFRESH
# -----------------------------

time.sleep(15)
st.rerun()