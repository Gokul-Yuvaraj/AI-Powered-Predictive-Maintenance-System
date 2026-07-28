from src.ai_assistant import generate_ai_advice

top_features = [
    ["Torque", -2.13],
    ["Tool Wear", 1.42],
    ["Rotational Speed", -1.25]
]

input_data = {
    "Type": 1,
    "Air Temperature": 300,
    "Process Temperature": 310,
    "Rotational Speed": 1500,
    "Torque": 40,
    "Tool Wear": 100
}

response = generate_ai_advice(
    prediction=0,
    probability=0.02,
    top_features=top_features,
    input_data=input_data
)

print(response)