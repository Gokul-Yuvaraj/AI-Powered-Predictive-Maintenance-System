import streamlit as st
import pandas as pd
import csv
from datetime import datetime


from src.predict import predict_motor_health

from src.explain import (
    load_model,
    create_explainer,
    get_shap_values,
    get_waterfall_plot

)
import os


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

st.title("🔮 Single Machine Prediction")

st.markdown(
    """
Predict the health of an industrial machine using an optimized
XGBoost model with SHAP explainability.
"""
)
# ==========================================
# INPUTS
# ==========================================
st.markdown("---")
st.header("🔍 Predict New Machine")
motor_options = {
    "Type 0": 0,
    "Type 1": 1,
    "Type 2": 2,
}
motor_label = st.selectbox(
    "Motor Type",
    list(motor_options.keys())
)
motor_type = motor_options[motor_label]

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
    min_value=1168.0,
    max_value=2886.0,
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

predict_clicked = st.button(
    "🚀 Predict Machine Health",
    use_container_width=True
)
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
            datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
            ),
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
        st.success(
        "✅ Machine Status: HEALTHY"
        )
    else:
        st.error(
        "❌ Machine Status: FAILURE EXPECTED"
        )

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Failure Probability",
            f"{probability:.2%}"
        )

        st.progress(
            float(probability)
        )
        if probability < 0.30:

            st.success("Low Risk")

        elif probability < 0.70:

            st.warning("Moderate Risk")

        else:

            st.error("High Risk")

    with col2:
        prediction_text = (
            "🟢 Healthy"
            if prediction == 0
            else "🔴 Failure"
        )

        st.metric(
            "Prediction",
            prediction_text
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
    st.divider()
    st.subheader(
        "🧠 SHAP Explainability"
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
        "📊 Top Influential Features"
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
        "🔧 Maintenance Recommendations"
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
        st.info(
            f"• {recommendation}"
        )

    
    