from pathlib import Path
import joblib

# Model configuration
BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "scam_model_v2.joblib"

SUSPICIOUS_THRESHOLD = 0.45
SCAM_THRESHOLD = 0.80

# Load trained model
try:
    _model = joblib.load(MODEL_PATH)

    print("Hybrid ML model V2 loaded successfully!")

except Exception as e:
    print("ML model loading failed:", type(e).__name__)
    _model = None


def ml_predict(text):

    if _model is None:
        return {
            "label": "unavailable",
            "probability": None
        }

    if not text or not text.strip():
        return {
            "label": "unavailable",
            "probability": None
        }

    try:
        probability = float(
            _model.predict_proba([text])[0][1]
        )

        if probability >= SCAM_THRESHOLD:
            label = "scam"

        elif probability >= SUSPICIOUS_THRESHOLD:
            label = "suspicious"

        else:
            label = "safe"

        return {
            "label": label,
            "probability": round(probability, 3)
        }

    except Exception as e:
        print("ML prediction failed:", type(e).__name__)

        return {
            "label": "unavailable",
            "probability": None
        }


if __name__ == "__main__":

    messages = [
        "Congratulations you won a free iPhone",
        "Hi are you coming to college tomorrow",
        "Mee bank account block avutundi OTP cheppandi",
        "Pay registration fee to confirm your job",
        "Your salary has been credited successfully",
        "Invest money and get guaranteed daily returns",
        "Never share your OTP with anyone"
    ]

    print("\n===== ML MODEL V2 TESTING =====")

    for message in messages:

        result = ml_predict(message)

        print("\nMessage:", message)
        print("Prediction:", result["label"])
        print("ML Score:", result["probability"])