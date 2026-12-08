import os
import pickle
import time

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from alert import THRESHOLD, check_alert, read_alerts

FEATURES = ["temperature", "vibration", "pressure", "rpm", "humidity"]

st.set_page_config(page_title="Predictive Maintenance", layout="wide")
st.title("Predictive Maintenance Dashboard - Machine M1")


@st.cache_resource   # load the model only once, not on every refresh
def load_model():
    with open("model.pkl", "rb") as f:
        return pickle.load(f)


if not os.path.exists("model.pkl"):
    st.warning("model.pkl not found. Run train_model.py first.")
    st.stop()
if not os.path.exists("live_data.csv"):
    st.info("Waiting for live data... is data_generator.py running?")
    time.sleep(5)
    st.rerun()

saved = load_model()
model = saved["model"]
medians = saved["medians"]

df = pd.read_csv("live_data.csv").tail(50)
# missing reading -> use last known value, if still missing use training median
df[FEATURES] = df[FEATURES].ffill().fillna(medians)
latest = df.iloc[-1]

failure_prob = model.predict_proba(latest[FEATURES].to_frame().T)[0][1]
alert_fired = check_alert(failure_prob, latest["temperature"], latest["vibration"])

if alert_fired:
    st.error(f"ALERT: High failure risk ({failure_prob:.0%}). Schedule maintenance!")
else:
    st.success("Machine running normally")

st.caption(f"Last reading: {latest['timestamp']}")

# live sensor values
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Temperature (°C)", f"{latest['temperature']:.1f}")
col2.metric("Vibration (mm/s)", f"{latest['vibration']:.2f}")
col3.metric("Pressure (kPa)", f"{latest['pressure']:.1f}")
col4.metric("RPM", f"{latest['rpm']:.0f}")
col5.metric("Humidity (%)", f"{latest['humidity']:.1f}")

left, right = st.columns(2)

with left:
    gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=failure_prob * 100,
        title={"text": "Failure probability (%)"},
        gauge={
            "axis": {"range": [0, 100]},
            "bar": {"color": "black"},
            "steps": [
                {"range": [0, 40], "color": "lightgreen"},
                {"range": [40, THRESHOLD * 100], "color": "khaki"},
                {"range": [THRESHOLD * 100, 100], "color": "salmon"},
            ],
        },
    ))
    gauge.update_layout(height=300)
    st.plotly_chart(gauge)

with right:
    st.subheader("Temperature & vibration trend")
    # vibration is ~0.3 and temperature ~70, so scale vibration up to see both on one chart
    chart_df = pd.DataFrame({
        "temperature": df["temperature"].values,
        "vibration x100": df["vibration"].values * 100,
    })
    st.line_chart(chart_df, height=250)

st.subheader("Recent alerts")
alerts = read_alerts(10)
if alerts:
    for a in alerts:
        st.text(a)
else:
    st.write("No alerts yet.")

# TODO: improve later - support multiple machines with a dropdown
time.sleep(5)
st.rerun()
