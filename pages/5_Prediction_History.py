import streamlit as st
import pandas as pd

import os


if not os.path.exists(
    "reports"
):
    os.makedirs(
        "reports"
    )

# ======================================
# PREDICTION HISTORY
# ======================================

st.title("📜 Prediction History")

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

st.divider()

col1, col2 = st.columns(2)

with col1:

    prediction_filter = st.selectbox(

        "Prediction",

        [
            "All",
            "Healthy",
            "Failure"
        ]
    )

with col2:

    sort_order = st.selectbox(

        "Sort Probability",

        [
            "Highest First",
            "Lowest First"
        ]
    )

filtered_df = history.copy()

if prediction_filter == "Healthy":

    filtered_df = filtered_df[
        filtered_df["Prediction"] == 0
    ]

elif prediction_filter == "Failure":

    filtered_df = filtered_df[
        filtered_df["Prediction"] == 1
    ]

filtered_df = filtered_df.sort_values(

    by="Probability",

    ascending=(sort_order=="Lowest First")
)

display_df = filtered_df.copy()

display_df["Probability"] = (

    display_df["Probability"] * 100

).round(2).astype(str) + "%"

st.divider()

st.subheader("History")

st.dataframe(

    display_df,

    use_container_width=True
)

st.divider()

healthy = len(

    filtered_df[
        filtered_df["Prediction"] == 0
    ]
)

failure = len(

    filtered_df[
        filtered_df["Prediction"] == 1
    ]
)

col1,col2,col3 = st.columns(3)

col1.metric(

    "Total",

    len(filtered_df)
)

col2.metric(

    "Healthy",

    healthy
)

col3.metric(

    "Failure",

    failure
)

st.divider()

csv = filtered_df.to_csv(index=False)

st.download_button(

    "⬇ Download History",

    csv,

    "Prediction_History.csv",

    "text/csv"
)

st.divider()

if st.button("🗑 Clear Prediction History"):

    history.iloc[0:0].to_csv(

        history_path,

        index=False
    )

    st.success(

        "History cleared successfully."

    )

    st.rerun()

    