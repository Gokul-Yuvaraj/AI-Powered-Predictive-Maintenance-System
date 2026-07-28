import streamlit as st
import pandas as pd

from src.predict import predict_motor_health


import os



if not os.path.exists(
    "reports"
):
    os.makedirs(
        "reports"
    )

st.title("📂 Batch Machine Prediction")

st.markdown(
    """
Predict the health of multiple industrial machines simultaneously
by uploading a CSV file.
"""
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

    required_columns = [
        "Type",
        "Air_temperature",
        "Process_temperature",
        "Rotational_speed",
        "Torque",
        "Tool_wear"
    ]


    missing = [
        col
        for col in required_columns
        if col not in batch_df.columns
    ]

    if missing:

        st.error(
            f"Missing columns: {', '.join(missing)}"
        )

        st.stop()

    st.subheader("Uploaded Data")
    st.info(
        f"""
    **Rows Detected:** {len(batch_df)}

    **Columns Detected:** {len(batch_df.columns)}
    """
    )

    st.dataframe(
        batch_df,
        use_container_width=True
    )

    
    if st.button("🚀 Run Batch Prediction"):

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

        st.success(
            f"✅ Successfully analyzed {len(batch_df)} machines."
        )

        healthy = predictions.count("Healthy")
        failure = predictions.count("Failure")

        avg_probability = (
            sum(probabilities) / len(probabilities)
        ) * 100

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "🟢 Healthy",
            healthy
        )

        col2.metric(
            "🔴 Failures",
            failure
        )

        col3.metric(   
            "⚠ Average Risk",
            f"{avg_probability:.2f}%"
        )

        
        st.subheader("📊 Prediction Results")

        batch_df = batch_df.sort_values(
            by="Failure Probability",
            ascending=False
        )

        display_df = batch_df.copy()

        display_df["Failure Probability"] = (
            display_df["Failure Probability"] * 100
        ).round(2).astype(str) + "%"

        st.dataframe(
            display_df,
            use_container_width=True
        )

        high_risk = batch_df[
            batch_df["Failure Probability"] > 0.50
        ]

        if not high_risk.empty:

            st.subheader("🚨 High Risk Machines")
            st.caption(
                f"{len(high_risk)} machine(s) require immediate attention."
            )
            st.dataframe(
                high_risk,
                use_container_width=True
            )


       

        csv = batch_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="⬇ Download Prediction Results",
            data=csv,
            file_name="batch_prediction_results.csv",
            mime="text/csv"
        )
