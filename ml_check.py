"""ML engine for ScamGuard AI: loads the trained model and scores a message."""
from pathlib import Path
import joblib

MODEL_PATH = Path(__file__).parent / "scam_model.joblib"

try:
    _model = joblib.load(MODEL_PATH)
except Exception as e:
    print("ML model not loaded:", type(e).__name__)
    _model = None


def ml_predict(text):
    """Return {"label": "scam"|"suspicious"|"safe"|"unavailable", "probability": float}."""
    if _model is None:
        return {"label": "unavailable", "probability": None}
    prob = float(_model.predict_proba([text])[0][1])
    if prob >= 0.80:
        label = "scam"
    elif prob >= 0.40:
        label = "suspicious"
    else:
        label = "safe"
    return {"label": label, "probability": round(prob, 3)}


if __name__ == "__main__":
    for t in ["Congratulations! You won a free prize, click the link",
              "Hi, are you coming to class tomorrow?",
              "Mee bank account block avutundi. OTP cheppandi"]:
        print(t, "->", ml_predict(t))