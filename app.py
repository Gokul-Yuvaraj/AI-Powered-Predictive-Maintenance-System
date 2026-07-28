from urllib import response

import streamlit as st
import pandas as pd
import csv
from datetime import datetime
from src.ai_assistant import generate_ai_advice
import plotly.express as px
import plotly.graph_objects as go

from src.predict import predict_motor_health

from src.explain import (
    load_model,
    create_explainer,
    get_shap_values,
    get_waterfall_plot
)

from src.report import generate_pdf_report
import os

# ==========================================
# PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="Predictive Maintenance System",
    layout="wide"
)

st.title("Predictive Maintenance System")

st.caption(
    "Machine Failure Prediction using XGBoost and SHAP Explainability"
)

# ==========================================
# LOAD MODEL ONCE
# ==========================================

@st.cache_resource
def get_model():
    return load_model(
        "models/xgb_tuned.pkl"
    )

model = get_model()

if "prediction_done" not in st.session_state:
    st.session_state.prediction_done = False

if not os.path.exists(
    "reports"
):
    os.makedirs(
        "reports"
    )
# ==========================================
# DASHBOARD
# ==========================================

st.markdown("---")
st.header("📊 Dashboard Overview")

try:

    history_df = pd.read_csv("reports/history.csv")

    col1, col2, col3, col4 = st.columns(4)

    healthy_count = len(
        history_df[history_df["Prediction"] == 0]
    )

    failure_count = len(
        history_df[history_df["Prediction"] == 1]
    )

    avg_probability = (
        history_df["Probability"].mean() * 100
    )

    reports_generated = len(history_df)

    col1.metric(
        "🟢 Healthy",
        healthy_count
    )

    col2.metric(
        "🔴 Failures",
        failure_count
    )

    col3.metric(
        "⚠ Avg Risk",
        f"{avg_probability:.1f}%"
    )

    col4.metric(
        "📄 Reports",
        reports_generated
    )

except:

    st.info("No dashboard data available yet.")

try:

    prediction_counts = (
        history_df["Prediction"]
        .replace({
            0: "Healthy",
            1: "Failure"
        })
        .value_counts()
    )

    fig = px.pie(
        names=prediction_counts.index,
        values=prediction_counts.values,
        hole=0.5,
        title="Prediction Distribution"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

except:
    pass

try:

    history_df["Timestamp"] = pd.to_datetime(history_df["Timestamp"])

    fig = px.line(
        history_df,
        x="Timestamp",
        y="Probability",
        title="Failure Probability Trend",
        markers=True
    )

    fig.update_yaxes(tickformat=".0%")

    fig.update_yaxes(
        tickformat=".0%"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

except:
    pass



