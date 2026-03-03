# dashboard.py
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
import requests
from datetime import datetime, date, time as dtime

st.set_page_config(page_title="DevTime Dashboard", layout="wide")
st.title("📊 DevTime — Productivity Dashboard")

# =========================
# Config
# =========================
API_BASE = st.sidebar.text_input("Flask API Base URL", "http://127.0.0.1:5000")
DB_PATH  = "devtime.db"

# =========================
# Load data
# =========================
@st.cache_data(show_spinner=False)
def load_tasks(db_path: str) -> pd.DataFrame:
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query("SELECT * FROM tasks ORDER BY id DESC", conn)
    conn.close()
    # Convert timestamps
    def to_dt(x):
        try:
            return datetime.fromtimestamp(float(x))
        except Exception:
            return pd.NaT
    if "start_time" in df.columns:
        df["start_dt"] = df["start_time"].apply(to_dt)
    if "end_time" in df.columns:
        df["end_dt"] = df["end_time"].apply(to_dt)
    if "duration" in df.columns:
        df["duration_min"] = (df["duration"] / 60.0).round(2)
    return df

df = load_tasks(DB_PATH)

# =========================
# Top metrics
# =========================
col1, col2, col3 = st.columns(3)
total_tasks = len(df)
total_minutes = round(df["duration_min"].sum(), 2) if "duration_min" in df else 0
avg_per_task = round(df["duration_min"].mean(), 2) if total_tasks > 0 else 0
col1.metric("Total Tasks", total_tasks)
col2.metric("Total Time (min)", total_minutes)
col3.metric("Avg / Task (min)", avg_per_task)

# =========================
# Logs table
# =========================
st.subheader("Task Logs")
if df.empty:
    st.info("No tasks recorded yet. Start/stop tasks via the API and refresh.")
else:
    show_cols = ["id", "task_name", "start_dt", "end_dt", "duration_min"]
    show_cols = [c for c in show_cols if c in df.columns]
    st.dataframe(df[show_cols], use_container_width=True)

# =========================
# Aggregate by task type (simple mapping)
# =========================
def map_type(name: str) -> str:
    n = str(name).lower()
    if "bug" in n or "fix" in n: return "bugfix"
    if "review" in n:            return "review"
    if "test" in n:              return "testing"
    if "doc" in n:               return "docs"
    if "refactor" in n:          return "refactor"
    if "feature" in n or "dev" in n: return "feature"
    return "other"

if not df.empty:
    st.subheader("Time Spent by Task Type (minutes)")
    df["task_type"] = df["task_name"].apply(map_type)
    summary = df.groupby("task_type")["duration_min"].sum().reset_index().sort_values("duration_min", ascending=False)

    fig, ax = plt.subplots()
    ax.bar(summary["task_type"], summary["duration_min"])
    ax.set_xlabel("Task Type")
    ax.set_ylabel("Total Minutes")
    st.pyplot(fig, use_container_width=True)

# =========================
# Prediction panel
# =========================
st.subheader("🔮 Predict Expected Duration (min)")
with st.form("predict_form"):
    task_name = st.text_input("Task name", "Bug Fixing")
    # pick a date + time to compute day_of_week/is_weekend/start_hour
    pred_date = st.date_input("Date", value=date.today())
    pred_time = st.time_input("Start time", value=dtime(10, 0))
    # derive features
    dt_obj = datetime.combine(pred_date, pred_time)
    start_hour  = dt_obj.hour
    day_of_week = dt_obj.weekday()  # 0=Mon ... 6=Sun
    is_weekend  = 1 if day_of_week >= 5 else 0

    # one-hot type features to match your model
    types = ["bugfix","feature","testing","docs","review","refactor","other"]
    # infer type from task_name
    inferred = map_type(task_name)
    chosen = st.selectbox("Task type (auto-inferred)", types, index=types.index(inferred))

    submitted = st.form_submit_button("Predict")

if submitted:
    # Build JSON payload in the exact format your /predict expects
    payload = {
        "start_hour": start_hour,
        "day_of_week": day_of_week,
        "is_weekend": is_weekend,
        "type_bugfix": 1 if chosen == "bugfix" else 0,
        "type_feature": 1 if chosen == "feature" else 0,
        "type_testing": 1 if chosen == "testing" else 0,
        "type_docs": 1 if chosen == "docs" else 0,
        "type_review": 1 if chosen == "review" else 0,
        "type_refactor": 1 if chosen == "refactor" else 0,
        "type_other": 1 if chosen == "other" else 0,
    }

    try:
        resp = requests.post(f"{API_BASE}/predict", json=payload, timeout=8)
        if resp.status_code == 200:
            out = resp.json()
            st.success(f"Predicted duration: **{out.get('predicted_duration_min', 'N/A')} min**")
            st.json(out)
        else:
            st.error(f"API error {resp.status_code}: {resp.text}")
    except Exception as e:
        st.error(f"Failed to call API: {e}")
