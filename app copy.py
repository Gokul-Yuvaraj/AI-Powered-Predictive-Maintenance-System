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


# ==========================================
# INPUTS
# ==========================================
st.markdown("---")
st.header("🔍 Predict New Machine")
motor_type = st.selectbox(
    "Motor Type",
    [0, 1, 2]
)

air_temp = st.number_input(
    "Air Temperature [K]",
    min_value=295.0,
    max_value=305.0,
    value=300.0
)

process_temp = st.number_input(
    "Process Temperature [K]",
    min_value=305.0,
    max_value=315.0,
    value=310.0
)

rotational_speed = st.number_input(
    "Rotational Speed [RPM]",
    min_value=1100.0,
    max_value=3000.0,
    value=1500.0
)

torque = st.number_input(
    "Torque [Nm]",
    min_value=0.0,
    max_value=80.0,
    value=40.0
)

tool_wear = st.number_input(
    "Tool Wear [min]",
    min_value=0,
    max_value=250,
    value=50
)

# ==========================================
# PREDICT
# ==========================================

predict_clicked = st.button("Predict")

if predict_clicked:

    prediction, probability = predict_motor_health(
        motor_type,
        air_temp,
        process_temp,
        rotational_speed,
        torque,
        tool_wear
    )
    st.session_state.prediction_done = True

    st.session_state.prediction = prediction
    st.session_state.probability = probability
    with open(
    "reports/history.csv",
    "a",
    newline=""
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            datetime.now(),
            motor_type,
            air_temp,
            process_temp,
            rotational_speed,
            torque,
            tool_wear,
            prediction,
            probability
        ])

    # ======================================
    # STATUS
    # ======================================

    if prediction == 0:
        st.success("Machine Healthy")
    else:
        st.error("Failure Expected")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Failure Probability",
            f"{probability:.2%}"
        )

        st.progress(
            float(probability)
        )

    with col2:
        st.metric(
            "Prediction",
            "Healthy" if prediction == 0 else "Failure"
        )

    # ======================================
    # INPUT DATA
    # ======================================

    input_df = pd.DataFrame({
        "Type": [motor_type],
        "Air_temperature": [air_temp],
        "Process_temperature": [process_temp],
        "Rotational_speed": [rotational_speed],
        "Torque": [torque],
        "Tool_wear": [tool_wear]
    })

    # ======================================
    # SHAP
    # ======================================

    explainer = create_explainer(
        model
    )

    shap_values = get_shap_values(
        explainer,
        input_df
    )

    st.subheader(
        "Prediction Explanation"
    )

    fig = get_waterfall_plot(
        explainer,
        shap_values,
        input_df
    )

    st.pyplot(fig)

    # ======================================
    # TOP FACTORS
    # ======================================

    shap_df = pd.DataFrame({
        "Feature": input_df.columns,
        "Impact": shap_values[0]
    })

    shap_df["Absolute Impact"] = (
        shap_df["Impact"].abs()
    )

    top_features = (
        shap_df
        .sort_values(
            by="Absolute Impact",
            ascending=False
        )
        .head(3)
    )

    st.subheader(
        "Top Factors Affecting Prediction"
    )

    st.dataframe(
        top_features[
            ["Feature", "Impact"]
        ],
        use_container_width=True
    )
    
    # ======================================
    # RECOMMENDATIONS
    # ======================================

    st.subheader(
        "Maintenance Recommendations"
    )
    

    recommendations = []

    if torque > 70:
        recommendations.append(
            "High torque detected. Inspect mechanical load."
        )

    if tool_wear > 150:
        recommendations.append(
            "Tool wear is high. Schedule replacement."
        )

    if rotational_speed < 1200:
        recommendations.append(
            "Low rotational speed detected. Check motor condition."
        )

    if air_temp > 305:
        recommendations.append(
            "Air temperature is unusually high."
        )

    if process_temp > 315:
        recommendations.append(
            "Process temperature is elevated."
        )

    if not recommendations:
        st.success(
            "No major maintenance concerns found."
        )

    for recommendation in recommendations:
        st.warning(
            recommendation
        )

    
    
    # ======================================
    # PDF REPORT
    # ======================================

    st.subheader(
        "Export Report"
    )

    report_path = (
        "reports/latest_report.pdf"
    )

    input_data = {
        "Type": motor_type,
        "Air Temperature": air_temp,
        "Process Temperature": process_temp,
        "Rotational Speed": rotational_speed,
        "Torque": torque,
        "Tool Wear": tool_wear
    }

    top_factor_rows = []

    for _, row in top_features.iterrows():

        top_factor_rows.append([
            row["Feature"],
            round(
                row["Impact"],
                4
            )
        ])

    pdf_recommendations = (
        recommendations
        if recommendations
        else [
            "No major maintenance concerns found."
        ]
    )
    ai_response = generate_ai_advice(
        prediction=prediction,
        probability=probability,
        top_features=top_factor_rows,
        input_data=input_data
    )
    st.subheader("🤖 AI Maintenance Assistant")

    st.markdown(ai_response)
    

    generate_pdf_report(
        filename="reports/latest_report.pdf",
        prediction=prediction,
        probability=probability,
        input_data=input_data,
        top_features=top_factor_rows,
        recommendations=pdf_recommendations
    )

    st.session_state.input_data = input_data

    st.session_state.top_factor_rows = top_factor_rows

    st.session_state.pdf_recommendations = pdf_recommendations

   
    if os.path.exists(
        report_path
    ):

        with open(
            report_path,
            "rb"
        ) as pdf_file:

            st.download_button(
                label="⬇ Download PDF Report",
                data=pdf_file,
                file_name="Predictive_Maintenance_Report.pdf",
                mime="application/pdf"
            )
# ======================================
# HISTORY
# ======================================

st.divider()

st.subheader(
    "Prediction History"
)

try:

    history = pd.read_csv(
        "reports/history.csv"
    )

    st.dataframe(
        history.tail(10),
        use_container_width=True
    )

except Exception:

    st.info(
        "No prediction history available yet."
    )

# ======================================
# BATCH PREDICTION
# ======================================

st.divider()

st.header("📂 Batch Prediction")
with open(
    "sample/sample_batch.csv",
    "rb"
) as sample_file:

    st.download_button(
        label="⬇ Download Sample CSV",
        data=sample_file,
        file_name="sample_batch.csv",
        mime="text/csv"
    )

uploaded_file = st.file_uploader(
    "Upload CSV File",
    type=["csv"]
)
if uploaded_file is not None:

    batch_df = pd.read_csv(uploaded_file)

    st.subheader("Uploaded Data")

    st.dataframe(
        batch_df.head(),
        use_container_width=True
    )

    if st.button("🚀 Predict All Machines"):

        predictions = []
        probabilities = []

        for _, row in batch_df.iterrows():

            prediction, probability = predict_motor_health(
                motor_type=row["Type"],
                air_temp=row["Air_temperature"],
                process_temp=row["Process_temperature"],
                rotational_speed=row["Rotational_speed"],
                torque=row["Torque"],
                tool_wear=row["Tool_wear"]
            )

            predictions.append(
                "Healthy" if prediction == 0 else "Failure"
            )

            probabilities.append(probability)

        batch_df["Prediction"] = predictions

        batch_df["Failure Probability"] = probabilities

        st.success("Batch Prediction Completed!")

        st.subheader("Prediction Results")

        st.dataframe(
            batch_df,
            use_container_width=True
        )

        csv = batch_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="⬇ Download Prediction Results",
            data=csv,
            file_name="batch_prediction_results.csv",
            mime="text/csv"
        )

# ======================================
# ANALYTICS DASHBOARD
# ======================================

st.divider()

st.header("📊 Analytics Dashboard")
try:

    analytics_df = pd.read_csv(
        "reports/history.csv"
    )

except:

    analytics_df = None

if analytics_df is not None:

    st.subheader("Failure Distribution")

    prediction_counts = (
        analytics_df["Prediction"]
        .replace({
            0: "Healthy",
            1: "Failure"
        })
        .value_counts()
    )

    fig = px.pie(
        names=prediction_counts.index,
        values=prediction_counts.values,
        hole=0.5
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )
    st.subheader(
        "Failure Probability Distribution"
    )

    fig = px.histogram(
        analytics_df,
        x="Probability",
        nbins=20,
        title="Failure Probability Histogram"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )
    st.subheader(
        "Torque vs Failure Probability"
    )

    fig = px.scatter(
        analytics_df,
        x="Torque",
        y="Probability",
        color="Prediction",
        size="Probability",
        hover_data=["RPM"]
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )
    st.subheader(
        "Top 10 Highest Risk Predictions"
    )

    highest_risk = analytics_df.sort_values(
        by="Probability",
        ascending=False
    ).head(10)

    st.dataframe(
        highest_risk,
        use_container_width=True
    )
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Torque",
        f"{analytics_df['Torque'].mean():.2f} Nm"
    )

    col2.metric(
        "Average RPM",
        f"{analytics_df['RPM'].mean():.0f}"
    )

    col3.metric(
        "Average Tool Wear",
        f"{analytics_df['ToolWear'].mean():.0f} min"
    )
