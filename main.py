from fastapi import FastAPI
from pydantic import BaseModel,Field
from pathlib import Path
from detector import check_message, get_verdict, is_otp_safety_advice
from ai_check import ask_ai
from ml_check import ml_predict
from fastapi.staticfiles import StaticFiles
from database import init_db, safe_save_scan,get_stats

app = FastAPI()
init_db()


class Message(BaseModel):
    text: str = Field(max_length=10000)


def combine(rule_verdict, ai_label, ml_label=None, text=""):

    # Strong rule-based detection
    if rule_verdict == "LIKELY SCAM":
        return "LIKELY SCAM"

    # Gemini identifies a scam
    if ai_label == "scam":
        return "LIKELY SCAM"

    # Suspicious rules or AI findings
    if (
        rule_verdict.startswith("SUSPICIOUS")
        or ai_label == "suspicious"
    ):
        return "SUSPICIOUS, be careful"

    # Strong ML warning
    if ml_label == "scam":
        return "SUSPICIOUS, be careful"

    # Resolve low-confidence ML warnings
    # using rules and contextual AI analysis
    if ml_label == "suspicious":

        if rule_verdict == "Looks safe" and ai_label == "safe":
            return "Looks safe"

        return "SUSPICIOUS, be careful"

    # AI unavailable
    if ai_label == "unavailable":
        return "INCONCLUSIVE - AI unavailable"

    # No warning signs detected
    if ai_label == "safe":
        return "Looks safe"

    return "INCONCLUSIVE"

def analyze(text):
    score, found = check_message(text)
    rule_verdict = get_verdict(score)
    if rule_verdict == "LIKELY SCAM":
        ai = {"label": "skipped", "reason": "Rules were already confident"}
    else:
        ai = ask_ai(text)
    ml = ml_predict(text)
    return {
        "rules": {"score": score, "found": found, "verdict": rule_verdict},
        "ai": ai,
        "ml": ml,
        "final_verdict": combine(
    rule_verdict,
    ai["label"],
    ml["label"],
    text
),
    }



def make_reply(result):

    final = result["final_verdict"]
    found = result["rules"]["found"]
    ai = result["ai"]
    ml = result["ml"]

    lines = []

    if final == "LIKELY SCAM":
        lines.append("⚠️ LIKELY SCAM")

    elif final.startswith("SUSPICIOUS"):
        lines.append("⚠️ SUSPICIOUS, be careful")

    elif final.startswith("INCONCLUSIVE"):
        lines.append("⚠️ Unable to complete AI analysis.")
        lines.append("Please treat this message with caution.")

    else:
        lines.append(
            "No warning signs detected by the available checks. "
            "This does not guarantee the message is safe."
        )

    if found:
        lines.append("\n🔍 Warning signs: " + ", ".join(found))

    # Machine Learning Analysis
    lines.append("\n🧠 Machine Learning Analysis")

    if ml["label"] == "unavailable":
        lines.append("ML model is currently unavailable.")
    else:
        lines.append(f"Prediction: {ml['label'].upper()}")

        probability = ml.get("probability")

        if probability is not None:
            lines.append(
                f"Estimated scam probability: {probability * 100:.1f}%"
            )

    # Gemini AI Analysis
    lines.append("\n🤖 Gemini AI Analysis")

    if ai["label"] == "skipped":
        lines.append("Skipped because the rules were already confident.")

    elif ai["label"] == "unavailable":
        lines.append("AI analysis is currently unavailable.")

    else:
        lines.append(f"Prediction: {ai['label'].upper()}")
        lines.append(ai.get("reason", ""))

    # Safety Advice
    if final != "Looks safe":
        lines.append("\n🛡️ Safety Advice")
        lines.append(
            "Don't click suspicious links, share OTPs or send money. "
            "Report cyber fraud in India at 1930 or cybercrime.gov.in"
        )

    return "\n".join(lines)




@app.get("/")
def home():
    return {"message": "Scam Detector API is running"}


@app.post("/check")
def check(msg: Message):
    result = analyze(msg.text)

    safe_save_scan(result, source="website")

    return result

@app.get("/stats")
def stats():
    return get_stats()



BASE_DIR = Path(__file__).parent
app.mount("/frontend", StaticFiles(directory=BASE_DIR / "frontend", html=True), name="frontend")