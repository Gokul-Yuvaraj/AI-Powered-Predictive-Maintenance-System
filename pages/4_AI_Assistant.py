import os

import pandas as pd
import streamlit as st

from src.ai_assistant import generate_ai_advice


st.title("🤖 AI Maintenance Assistant")

st.markdown(
    """
Generate a professional AI-powered maintenance report based on the latest prediction.
"""
)

# ======================================
# LOAD HISTORY
# ======================================

history_path = "reports/history.csv"

if not os.path.exists(history_path):

    st.warning(
        "No prediction history found."
    )

    st.stop()

history = pd.read_csv(history_path)

if history.empty:

    st.info(
        "Prediction history is empty."
    )

    st.stop()

# ======================================
# SELECT PREDICTION
# ======================================

st.divider()

st.subheader("Select Prediction")

history = history.reset_index(drop=True)

prediction_index = st.selectbox(
    "Choose a Prediction",
    history.index[::-1],
    format_func=lambda x: f"Prediction #{x + 1} | {history.loc[x, 'Timestamp']}"
)

selected = history.loc[prediction_index]

# ======================================
# SUMMARY
# ======================================

st.divider()

st.subheader("Prediction Summary")

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Prediction",
        "Failure" if selected["Prediction"] == 1 else "Healthy"
    )

with col2:

    st.metric(
        "Failure Probability",
        f"{selected['Probability'] * 100:.2f}%"
    )

with col3:

    st.metric(
        "Motor Type",
        int(selected["Type"])
    )

summary_df = pd.DataFrame({
    "Parameter": [
        "Air Temperature",
        "Process Temperature",
        "Rotational Speed",
        "Torque",
        "Tool Wear"
    ],
    "Value": [
        selected["AirTemp"],
        selected["ProcessTemp"],
        selected["RPM"],
        selected["Torque"],
        selected["ToolWear"]
    ]
})

st.dataframe(
    summary_df,
    use_container_width=True
)

# ======================================
# GENERATE AI REPORT
# ======================================

st.divider()

if st.button("🤖 Generate AI Maintenance Report"):

    with st.spinner("Generating AI Maintenance Report..."):

        input_data = {
            "Type": int(selected["Type"]),
            "Air Temperature": selected["AirTemp"],
            "Process Temperature": selected["ProcessTemp"],
            "Rotational Speed": selected["RPM"],
            "Torque": selected["Torque"],
            "Tool Wear": selected["ToolWear"]
        }

        top_features = [
            ["Torque", selected["Torque"]],
            ["Tool Wear", selected["ToolWear"]],
            ["Rotational Speed", selected["RPM"]]
        ]

        ai_report = generate_ai_advice(
            prediction=int(selected["Prediction"]),
            probability=float(selected["Probability"]),
            input_data=input_data,
            top_features=top_features
        )

    st.success("AI Maintenance Report Generated")

    st.markdown(ai_report)

# ======================================
# FOOTER
# ======================================

st.divider()

st.info(
    """
The AI report is generated using your latest machine prediction data.
It provides maintenance recommendations, risk assessment,
and preventive actions based on the machine's operating conditions.
"""
)