import pickle
import pandas as pd


# Load trained model
with open("models/xgb_tuned.pkl", "rb") as file:
    model = pickle.load(file)


def predict_motor_health(
    motor_type,
    air_temp,
    process_temp,
    rotational_speed,
    torque,
    tool_wear
):
    """
    Predict motor health
    Returns:
    0 = Healthy
    1 = Failure Expected
    """

    input_data = pd.DataFrame({
        "Type": [motor_type],
        "Air_temperature": [air_temp],
        "Process_temperature": [process_temp],
        "Rotational_speed": [rotational_speed],
        "Torque": [torque],
        "Tool_wear": [tool_wear]
    })

    prediction = model.predict(input_data)[0]

    probability = model.predict_proba(
        input_data
    )[0][1]

    return prediction, probability


if __name__ == "__main__":

    result, prob = predict_motor_health(
        motor_type=1,
        air_temp=300,
        process_temp=310,
        rotational_speed=1500,
        torque=40,
        tool_wear=100
    )

    print("Prediction:", result)
    print("Failure Probability:", prob)