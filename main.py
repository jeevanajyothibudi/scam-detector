from fastapi import FastAPI, Form
from fastapi.responses import Response
from pydantic import BaseModel,Field
from pathlib import Path
from twilio.twiml.messaging_response import MessagingResponse
from detector import check_message, get_verdict
from ai_check import ask_ai
from ml_check import ml_predict
from fastapi.staticfiles import StaticFiles

app = FastAPI()


class Message(BaseModel):
    text: str = Field(max_length=10000)



def combine(rule_verdict, ai_label, ml_label=None):

    # Strong rule-based detection
    if rule_verdict == "LIKELY SCAM":
        return "LIKELY SCAM"

    # AI detects scam
    if ai_label == "scam":
        return "LIKELY SCAM"

    # Any engine (rules, AI or trained ML model) detects suspicious activity
    if (rule_verdict.startswith("SUSPICIOUS") or ai_label == "suspicious"
            or ml_label in ("scam", "suspicious")):
        return "SUSPICIOUS, be careful"

    # AI unavailable: do not claim the message is safe
    if ai_label == "unavailable":
        return "INCONCLUSIVE - AI unavailable"

    # Both assessments found no warning signs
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
        "final_verdict": combine(rule_verdict, ai["label"], ml["label"]),
    }


def make_reply(result):

    final = result["final_verdict"]
    found = result["rules"]["found"]
    ai = result["ai"]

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
        lines.append("Warning signs: " + ", ".join(found))

    if ai["label"] in ("scam", "suspicious"):
        lines.append("AI says: " + ai["reason"])

    if final != "Looks safe":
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
    return analyze(msg.text)


@app.post("/whatsapp")
def whatsapp(Body: str = Form("")):
    text = Body.strip()
    if not text:
        reply = "Forward me a message and I will check it for scam signs."
    else:
        reply = make_reply(analyze(text))
    resp = MessagingResponse()
    resp.message(reply)
    return Response(content=str(resp), media_type="application/xml")

BASE_DIR = Path(__file__).parent
app.mount("/frontend", StaticFiles(directory=BASE_DIR / "frontend", html=True), name="frontend")