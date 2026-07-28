import os

from groq import Groq
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Create Groq client
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def generate_ai_advice(
    prediction,
    probability,
    top_features,
    input_data
):
    """
    Generate AI-powered maintenance advice using Groq.
    """

    status = (
        "Machine Healthy"
        if prediction == 0
        else "Failure Expected"
    )

    feature_text = ""

    for feature in top_features:
        feature_text += f"- {feature[0]} (Impact: {feature[1]})\n"

    parameter_text = ""

    for key, value in input_data.items():
        parameter_text += f"{key}: {value}\n"

    prompt = f"""
    You are an experienced Industrial Predictive Maintenance Engineer specializing in AI-driven maintenance and reliability engineering.

    Analyze the following machine information and generate a professional maintenance report.

    ==============================
    MACHINE INFORMATION
    ==============================

    Prediction:
    {"Failure Expected" if prediction == 1 else "Machine Healthy"}

    Failure Probability:
    {probability:.2%}

    Input Parameters:
    {input_data}

    Most Influential Features (SHAP):
    {top_features}

    ==============================
    YOUR TASK
    ==============================

    Write a professional maintenance report using the EXACT format below.

    # Executive Summary
    Briefly summarize the current machine condition.

    # Risk Assessment
    Classify the machine as one of the following:
    - Very Low
    - Low
    - Moderate
    - High
    - Critical

    Explain why.

    # Root Cause Analysis
    Explain the likely reasons for the prediction based on the operating parameters and SHAP feature importance.


    # Key Contributing Factors
    Mention the most influential parameters and explain how each contributes to the current machine condition.

    # Recommended Maintenance Actions
    Provide 5 to 7 clear maintenance recommendations ordered by priority.

    # Estimated Operational Impact
    Explain the possible consequences if maintenance is ignored.

    # Maintenance Priority
    State one of:
    - Immediate
    - Within 24 Hours
    - Within One Week
    - Routine Maintenance

    Explain why.

    # Estimated Downtime
    Estimate realistic maintenance downtime.

    # Preventive Recommendations
    Provide long-term recommendations to reduce future failures.

    # Overall Conclusion
    Provide a concise professional conclusion suitable for an engineering maintenance report.

    IMPORTANT RULES:

    - Use professional engineering language.
    - Do NOT use emojis.
    - Do NOT use bullet points unless listing recommendations.
    - Keep the report concise but informative.
    - Do NOT mention that you are an AI.
    - Base all conclusions only on the supplied machine data.
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.4
    )

    return response.choices[0].message.content