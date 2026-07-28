import shap
import pickle
import matplotlib.pyplot as plt


def load_model(model_path):
    """
    Load trained model
    """
    with open(model_path, "rb") as file:
        model = pickle.load(file)

    return model


def create_explainer(model):
    """
    Create SHAP explainer
    """
    return shap.TreeExplainer(model)


def get_shap_values(explainer, X):
    """
    Generate SHAP values
    """
    return explainer.shap_values(X)


def get_waterfall_plot(
    explainer,
    shap_values,
    X,
    sample_index=0
):
    """
    Return waterfall plot figure
    """

    fig = plt.figure(figsize=(12, 8))

    shap.plots.waterfall(
        shap.Explanation(
            values=shap_values[sample_index],
            base_values=explainer.expected_value,
            data=X.iloc[sample_index],
            feature_names=X.columns
        ),
        show=False
    )

    return fig