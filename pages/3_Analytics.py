import os
import plotly.graph_objects as go
import pandas as pd
import plotly.express as px
import streamlit as st


st.title("📊 Analytics Dashboard")

st.markdown(
    """
Analyze historical prediction results, identify high-risk machines,
and monitor maintenance trends using interactive visualizations.
"""
)

# ======================================
# CHECK REPORTS FOLDER
# ======================================

if not os.path.exists("reports"):
    os.makedirs("reports")

history_path = "reports/history.csv"

# ======================================
# LOAD HISTORY
# ======================================

if not os.path.exists(history_path):

    st.warning(
        "No prediction history found yet."
    )

    st.stop()

analytics_df = pd.read_csv(history_path)

if analytics_df.empty:

    st.warning(
        "Prediction history is empty."
    )

    st.stop()

# ======================================
# CONVERT TIMESTAMP
# ======================================

analytics_df["Timestamp"] = pd.to_datetime(
    analytics_df["Timestamp"],
    errors="coerce"
)

analytics_df = analytics_df.dropna(
    subset=["Timestamp"]
)

# ======================================
# FILTERS
# ======================================

col1, col2 = st.columns(2)

with col1:

    time_filter = st.selectbox(

        "Time Range",

        [
            "All Time",
            "Last 7 Days",
            "Last 30 Days"
        ]
    )

with col2:

    prediction_filter = st.selectbox(

        "Prediction",

        [
            "All",
            "Healthy",
            "Failure"
        ]
    )

# ======================================
# APPLY FILTERS
# ======================================

filtered_df = analytics_df.copy()

if time_filter == "Last 7 Days":

    filtered_df = filtered_df[
        filtered_df["Timestamp"]
        >=
        (
            pd.Timestamp.now()
            -
            pd.Timedelta(days=7)
        )
    ]

elif time_filter == "Last 30 Days":

    filtered_df = filtered_df[
        filtered_df["Timestamp"]
        >=
        (
            pd.Timestamp.now()
            -
            pd.Timedelta(days=30)
        )
    ]

if prediction_filter == "Healthy":

    filtered_df = filtered_df[
        filtered_df["Prediction"] == 0
    ]

elif prediction_filter == "Failure":

    filtered_df = filtered_df[
        filtered_df["Prediction"] == 1
    ]

if filtered_df.empty:

    st.warning(
        "No records found for the selected filters."
    )

    st.stop()
# ======================================
# KPI CARDS
# ======================================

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

average_probability = (
    filtered_df["Probability"].mean()
    * 100
)

total_predictions = len(filtered_df)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "📄 Total",
    total_predictions
)

col2.metric(
    "🟢 Healthy",
    healthy
)

col3.metric(
    "🔴 Failures",
    failure
)

col4.metric(
    "⚠ Average Risk",
    f"{average_probability:.2f}%"
)

# ======================================
# PIE CHART
# ======================================
st.header("📈 Visualization")
st.divider()

left, right = st.columns(2)

with left:

    st.subheader("Prediction Distribution")

    prediction_counts = (
        filtered_df["Prediction"]
        .replace({
            0: "Healthy",
            1: "Failure"
        })
        .value_counts()
    )

    fig = px.pie(
        names=prediction_counts.index,
        values=prediction_counts.values,
        hole=0.55,
        color=prediction_counts.index,
        color_discrete_map={
            "Healthy": "#00CC96",
            "Failure": "#EF553B"
        }
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    st.subheader(
        "Failure Probability Distribution"
    )

    fig = px.histogram(
        filtered_df,
        x="Probability",
        nbins=20,
        color_discrete_sequence=["#636EFA"]
    )
    fig.update_xaxes(
        tickformat=".0%"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ======================================
# FAILURE TREND
# ======================================

st.divider()

st.subheader(
    "Failure Probability Trend"
)

trend_df = (
    filtered_df
    .sort_values("Timestamp")
)

fig = px.line(
    trend_df,
    x="Timestamp",
    y="Probability",
    markers=True
)
fig.update_yaxes(
    tickformat=".0%"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

if average_probability < 30:

    st.success(
        "Overall Fleet Risk : LOW"
    )

elif average_probability < 70:

    st.warning(
        "Overall Fleet Risk : MODERATE"
    )

else:

    st.error(
        "Overall Fleet Risk : HIGH"
    )

# ======================================
# TORQUE vs PROBABILITY
# ======================================

st.divider()

st.subheader(
    "Torque vs Failure Probability"
)

fig = px.scatter(
    filtered_df,
    x="Torque",
    y="Probability",
    color="Prediction",
    size="Probability",
    hover_data=[
        "RPM",
        "ToolWear"
    ],
    color_discrete_map={
        0:"#00CC96",
        1:"#EF553B"
    }
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ======================================
# TOP 10 HIGHEST RISK
# ======================================

st.divider()

st.subheader("🚨 Top 10 Highest Risk Predictions")

top_risk = (
    filtered_df
    .sort_values(
        by="Probability",
        ascending=False
    )
    .head(10)
)

display_top = top_risk[
    [
        "Timestamp",
        "Probability",
        "Torque",
        "RPM",
        "ToolWear"
    ]
].copy()

display_top["Probability"] = (
    display_top["Probability"] * 100
).round(2).astype(str) + "%"

display_top.rename(
    columns={
        "Probability":"Failure Risk"
    },
    inplace=True
)
st.dataframe(
    display_top,
    use_container_width=True
)



# ======================================
# DOWNLOAD ANALYTICS
# ======================================

st.divider()

st.subheader("⬇ Export Analytics")

csv = filtered_df.to_csv(index=False)

st.download_button(
    label="Download Analytics CSV",
    data=csv,
    file_name="Analytics_Report.csv",
    mime="text/csv"
)

# ======================================
# RISK GAUGE
# ======================================

st.divider()

st.subheader("⚠ Overall Machine Risk")

fig = go.Figure(
    go.Indicator(
        mode="gauge+number",
        value=average_probability,
        number={"suffix": "%"},
        title={"text": "Average Failure Risk"},
        gauge={
            "axis": {"range": [0, 100]},
            "bar": {"color": "red"},
            "steps": [
                {"range": [0, 30], "color": "lightgreen"},
                {"range": [30, 70], "color": "gold"},
                {"range": [70, 100], "color": "tomato"},
            ],
        },
    )
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ======================================
# SUMMARY
# ======================================

st.divider()

st.subheader("📌 Analytics Summary")

highest_probability = (
    filtered_df["Probability"].max() * 100
)

st.success(
    f"""
### Dashboard Summary

- Total Predictions : **{total_predictions}**
- Healthy Machines : **{healthy}**
- Failure Predictions : **{failure}**
- Highest Failure Probability : **{highest_probability:.2f}%**
- Average Failure Probability : **{average_probability:.2f}%**

This dashboard summarizes historical prediction data and helps maintenance engineers identify high-risk machines requiring immediate attention.
"""
)