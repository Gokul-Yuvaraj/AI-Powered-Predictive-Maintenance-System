import streamlit as st

st.title("ℹ️ About the Project")

st.markdown(
    """
## AI-Powered Predictive Maintenance System

This application is an end-to-end Machine Learning solution that predicts
industrial machine failures using sensor data and provides explainable,
AI-assisted maintenance recommendations.

The project demonstrates how Artificial Intelligence can support
predictive maintenance by helping engineers identify potential failures
before they occur, reducing downtime and maintenance costs.
"""
)

st.divider()

# ======================================
# PROJECT OVERVIEW
# ======================================

st.header("📌 Project Overview")

st.info(
    """
This project uses Machine Learning to analyze machine operating parameters
such as temperature, rotational speed, torque, and tool wear.

Using an optimized XGBoost model, the application predicts whether a
machine is likely to fail and provides explainable insights using SHAP
along with AI-generated maintenance recommendations.
"""
)

# ======================================
# FEATURES
# ======================================

st.divider()

st.header("🚀 Features")

features = [
    "🔮 Single Machine Failure Prediction",
    "📂 Batch Prediction using CSV Upload",
    "📊 Interactive Analytics Dashboard",
    "📜 Prediction History Management",
    "🤖 AI Maintenance Assistant (Groq LLM)",
    "📄 Professional PDF Report Generation",
    "🧠 SHAP Explainability",
    "📈 Interactive Plotly Visualizations",
    "⬇ Export Prediction Reports",
]

for feature in features:
    st.write(feature)

# ======================================
# TECHNOLOGY STACK
# ======================================

st.divider()

st.header("🛠 Technology Stack")

col1, col2 = st.columns(2)

with col1:

    st.subheader("Programming")

    st.write("- Python")
    st.write("- Streamlit")

    st.subheader("Machine Learning")

    st.write("- XGBoost")
    st.write("- Scikit-learn")
    st.write("- SHAP")
    st.write("- Pandas")
    st.write("- NumPy")

with col2:

    st.subheader("Visualization")

    st.write("- Plotly")
    st.write("- Matplotlib")

    st.subheader("AI")

    st.write("- Groq API")
    st.write("- Llama 3")

# ======================================
# MACHINE LEARNING PIPELINE
# ======================================

st.divider()

st.header("🧠 Machine Learning Pipeline")

st.code(
"""
Raw Dataset
      │
      ▼
Data Cleaning
      │
      ▼
Feature Engineering
      │
      ▼
SMOTE Balancing
      │
      ▼
Hyperparameter Tuning
      │
      ▼
XGBoost Model
      │
      ▼
Prediction
      │
      ▼
SHAP Explainability
      │
      ▼
AI Maintenance Report
""",
language="text"
)

# ======================================
# INPUT FEATURES
# ======================================

st.divider()

st.header("📋 Input Parameters")

parameters = {
    "Motor Type": "Machine category",
    "Air Temperature": "Ambient operating temperature",
    "Process Temperature": "Machine process temperature",
    "Rotational Speed": "Motor speed (RPM)",
    "Torque": "Applied motor torque (Nm)",
    "Tool Wear": "Accumulated tool wear (minutes)",
}

for key, value in parameters.items():
    st.write(f"**{key}** — {value}")

# ======================================
# DATASET
# ======================================

st.divider()

st.header("📂 Dataset")

st.success(
    """
Dataset Used:
AI4I 2020 Predictive Maintenance Dataset

Target Variable:
Machine Failure

The dataset contains machine operating parameters collected from
industrial equipment and is commonly used for predictive maintenance
research.
"""
)

# ======================================
# FUTURE IMPROVEMENTS
# ======================================

st.divider()

st.header("🚀 Future Improvements")

future = [
    "IoT Sensor Integration",
    "Real-time Machine Monitoring",
    "Remaining Useful Life (RUL) Prediction",
    "Email and SMS Alerts",
    "Cloud Deployment",
    "Database Integration",
    "Multi-user Authentication",
    "Mobile Dashboard",
]

for item in future:
    st.write(f"• {item}")

# ======================================
# DEVELOPER
# ======================================

st.divider()

st.header("👨‍💻 Developer")

st.markdown(
"""
**Developed by**

**Gokul Yuvaraj**

Bachelor of Technology (Electrical and Electronics Engineering)

VIT Vellore

Artificial Intelligence & Machine Learning Internship Project
"""
)

# ======================================
# VERSION
# ======================================

st.divider()

st.caption(
    "Version 1.0 | AI Predictive Maintenance System | 2026"
)