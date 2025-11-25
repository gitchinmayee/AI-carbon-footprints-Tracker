import os
import json
import pathlib
import psutil
import numpy as np
import pandas as pd
import requests
import streamlit as st
from dotenv import load_dotenv

# -------------------------------------------------------
# Load env
# -------------------------------------------------------
st.set_page_config(page_title="AI Carbon Dashboard", layout="wide")
load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "").strip()

# -------------------------------------------------------
# DeepSeek Online LLM Function
# -------------------------------------------------------
def call_deepseek(prompt):
    """Call DeepSeek Chat Model via API"""

    if not DEEPSEEK_API_KEY:
        raise RuntimeError("Missing DEEPSEEK_API_KEY in .env")

    url = "https://api.deepseek.com/chat/completions"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}"
    }

    payload = {
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 150,
        "temperature": 0.6
    }

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code != 200:
        raise RuntimeError(f"DeepSeek Error {response.status_code}: {response.text}")

    data = response.json()
    return data["choices"][0]["message"]["content"]


# -------------------------------------------------------
# CSS
# -------------------------------------------------------
st.markdown("""
<style>
.card {background:white; padding:18px; border-radius:12px;
       border:1px solid rgba(0,0,0,0.05); box-shadow:0 6px 18px rgba(0,0,0,0.04);}
.metric{font-size:28px; font-weight:700; color:#111827;}
.label{font-size:13px; color:#6b7280;}
.suggestion{background:#f9fff9; border-left:4px solid #10b981;
            padding:10px; border-radius:6px; margin:8px 0;}
</style>
""", unsafe_allow_html=True)


# -------------------------------------------------------
# Header
# -------------------------------------------------------
st.markdown("""
<div style='padding:16px; background:#eefaf0; border-left:5px solid #10b981;
            border-radius:8px; margin-bottom:14px;'>
  <h2 style='margin:0'>AI Carbon Footprint Dashboard</h2>
  <p style='margin:0; color:#374151;'>Online + Offline LLM Recommendations</p>
</div>
""", unsafe_allow_html=True)


# -------------------------------------------------------
# CSV Mapping
# -------------------------------------------------------
MODEL_TO_FILE = {
    "System (default)": "data/emissions.csv",
    "Healthcare Diagnosis Model": "data/emissions_healthcare.csv",
    "Finance — Credit Score Model": "data/emissions_finance.csv",
}

model_choice = st.selectbox("Select Model", list(MODEL_TO_FILE.keys()))
csv_path = MODEL_TO_FILE[model_choice]
st.caption(f"Reading file: `{csv_path}`")


# -------------------------------------------------------
# Load CSV
# -------------------------------------------------------
def load_emissions(path):
    p = pathlib.Path(path)
    if not p.exists():
        return None, f"File not found: {p.resolve()}"

    try:
        df = pd.read_csv(p)
        if "emissions" not in df.columns:
            return None, f"Missing 'emissions' column in {p.name}"
        return df, f"Loaded {p.name} ({len(df)} rows)"
    except Exception as e:
        return None, f"Error reading {p.name}: {e}"


df, msg = load_emissions(csv_path)

if df is None:
    st.error(msg)
    st.stop()

st.success(msg)

co2_mean = float(df["emissions"].mean())
co2_max = float(df["emissions"].max())
last_run = float(df["emissions"].iloc[-1])
runs = len(df)


# -------------------------------------------------------
# Layout
# -------------------------------------------------------
left, right = st.columns([2.2, 1.8])


# -------------------------------------------------------
# LEFT SECTION
# -------------------------------------------------------
with left:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("Emissions Overview")

    c1, c2, c3 = st.columns(3)
    c1.metric("Avg CO₂ (kg)", f"{co2_mean:.8f}")
    c2.metric("Peak CO₂ (kg)", f"{co2_max:.8f}")
    c3.metric("Runs", runs)

    st.line_chart(df["emissions"], height=220)
    st.markdown("</div>", unsafe_allow_html=True)

    # System Snapshot
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("System Snapshot")

    cpu = psutil.cpu_percent(interval=0.6)
    ram = psutil.virtual_memory().percent

    a, b = st.columns(2)
    a.write("CPU Usage"); a.progress(int(cpu)); a.write(f"{cpu}%")
    b.write("Memory Usage"); b.progress(int(ram)); b.write(f"{ram}%")

    st.markdown("</div>", unsafe_allow_html=True)

    # Forecast
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("5-Step Forecast")

    if len(df) >= 2:
        y = df["emissions"].tail(8).values
        x = np.arange(len(y))
        a, b = np.polyfit(x, y, 1)
        preds = [a*(len(y)+i) + b for i in range(5)]
        st.line_chart(list(y) + preds)
    else:
        st.info("Need at least 2 runs for forecasting.")

    st.markdown("</div>", unsafe_allow_html=True)

    # Carbon Cost
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("Carbon Cost Calculator")

    price = st.number_input("Carbon price per tonne", value=2000.0)
    curr = st.text_input("Currency", value="INR")

    st.write(f"Last run cost: {(last_run/1000)*price:.6f} {curr}")
    st.write(f"Average cost: {(co2_mean/1000)*price:.6f} {curr}")
    st.write(f"Annual estimate: {(co2_mean/1000)*price*365:.6f} {curr}")

    st.markdown("</div>", unsafe_allow_html=True)


# -------------------------------------------------------
# RIGHT SECTION
# -------------------------------------------------------
def offline_recs():
    return [
        "Use mixed precision FP16",
        "Reduce batch size",
        "Offload heavy runs to off-peak hours",
        "Use greener cloud regions",
    ]


def efficiency_score(cpu, ram, co2):
    cpu_factor = max(0, 100 - cpu)
    ram_factor = max(0, 100 - ram)
    co2_scaled = min(100, co2 * 1e6)
    co2_factor = max(0, 100 - co2_scaled)
    return max(0, min(100, 0.35*cpu_factor + 0.25*ram_factor + 0.40*co2_factor))


with right:

    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("AI Analysis (Online + Offline)")

    mode = st.radio("Mode:", ["Offline", "Online"])
    score = efficiency_score(cpu, ram, co2_mean)

    st.progress(int(score))
    st.metric("Efficiency Score", f"{score:.1f}/100")

    if st.button("Run Analysis"):
        if mode == "Offline":
            st.success("Offline Recommendations:")
            for rec in offline_recs():
                st.markdown(f"<div class='suggestion'>{rec}</div>", unsafe_allow_html=True)

        else:
            try:
                prompt = (
                    f"CPU={cpu:.1f}%, RAM={ram:.1f}%, CO2={co2_mean:.8f} kg. "
                    "Give 3 simple steps to reduce energy and CO2 emissions."
                )
                output = call_deepseek(prompt)
                st.success("DeepSeek Online Output:")
                st.write(output)
            except Exception as e:
                st.error(str(e))
                st.info("Offline fallback:")
                for rec in offline_recs():
                    st.write("• " + rec)

    st.markdown("</div>", unsafe_allow_html=True)

    # Alerts
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("CO₂ Alert System")

    threshold = st.number_input("Alert Threshold (kg/run)", value=0.00001, format="%.8f")
    if last_run > threshold:
        st.error(f"ALERT: {last_run:.8f} kg CO₂ (Above Threshold)")
    else:
        st.success(f"OK: {last_run:.8f} kg CO₂")

    st.markdown("</div>", unsafe_allow_html=True)

    # Eco-AI Assistant
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("Eco-AI Assistant")

    q = st.text_input("Ask something about sustainability…")

    if st.button("Ask Eco-AI"):
        if not q.strip():
            st.info("Type a question.")
        else:
            try:
                prompt = f"Answer this briefly with simple language: {q}"
                output = call_deepseek(prompt)
                st.success("Eco-AI Response:")
                st.write(output)
            except:
                st.info("Offline fallback:")
                for rec in offline_recs():
                    st.write("• " + rec)

    st.markdown("</div>", unsafe_allow_html=True)
