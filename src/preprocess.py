import pandas as pd
from sklearn.preprocessing import LabelEncoder


def preprocess(df):

    # Create a copy
    df = df.copy()

    # Remove unnecessary columns
    df.drop(
        ["UDI", 
        "Product ID",
        "TWF",
        "HDF",
        "PWF",
        "OSF",
        "RNF"],
        axis=1,
        inplace=True
    )

    # Convert Type column
    encoder = LabelEncoder()

    df["Type"] = encoder.fit_transform(
        df["Type"]
    )
    df.rename(columns={
        "Air temperature [K]": "Air_temperature",
        "Process temperature [K]": "Process_temperature",
        "Rotational speed [rpm]": "Rotational_speed",
        "Torque [Nm]": "Torque",
        "Tool wear [min]": "Tool_wear"
    }, inplace=True)
    
    
    return df