import joblib
from pathlib import Path

try:
    from .model_features import prepare_model_features
except ImportError:
    from model_features import prepare_model_features


MODEL_PATH = (
    Path(__file__).resolve().parent
    / "model"
    / "soc_stacking_model.joblib"
)


model = joblib.load(MODEL_PATH)


def predict_soc(raw_features):
    """
    Convert raw GEE features into the 22 model features
    and return the SOC prediction.
    """

    X_live = prepare_model_features(raw_features)

    prediction = model.predict(X_live)[0]

    return float(prediction)