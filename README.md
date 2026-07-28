# AI-Powered Predictive Maintenance System

An Explainable AI-based Predictive Maintenance System that predicts machine failures using **XGBoost**, explains predictions with **SHAP**, and provides AI-generated maintenance reports using a **Large Language Model (Groq LLM)**.

---

## Features

- 🔍 Single Machine Prediction
- 📂 Batch Prediction (CSV Upload)
- 📊 Analytics Dashboard
- 🧠 SHAP Explainability
- 🤖 AI Maintenance Assistant
- 📜 Prediction History
- 📄 PDF Report Generation
- 📈 Risk Assessment Dashboard

---

## Tech Stack

- Python
- Streamlit
- XGBoost
- SHAP
- Scikit-learn
- Pandas
- Plotly
- Groq API

---

## Dataset

This project uses the **AI4I 2020 Predictive Maintenance Dataset**.

Input Features:
- Type
- Air Temperature
- Process Temperature
- Rotational Speed (RPM)
- Torque
- Tool Wear

Target:
- Machine Failure (0 = Healthy, 1 = Failure)

---

## Project Structure

```
Predictive_Maintenance/
│
├── app.py
├── pages/
├── src/
├── models/
├── data/
├── reports/
├── requirements.txt
└── README.md
```

---

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/AI-Powered-Predictive-Maintenance-System.git
cd AI-Powered-Predictive-Maintenance-System

pip install -r requirements.txt

streamlit run app.py
```

---

## Model Performance

| Metric | Score |
|--------|-------|
| Accuracy | 98.4% |
| Precision | 83.7% |
| Recall | 74.3% |
| F1 Score | 78.7% |

---

## Explainability

This project uses **SHAP (SHapley Additive Explanations)** to identify the most influential features contributing to each prediction.

---

## Future Improvements

- Real-time IoT sensor integration
- Remaining Useful Life (RUL) prediction
- Cloud deployment
- Digital Twin integration

---

## Developer

**Gokul Yuvaraj**

B.Tech Electrical and Electronics Engineering (EEE)  
VIT Vellore

---

## License

This project is developed for academic and learning purposes.