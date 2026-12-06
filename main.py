from fastapi import FastAPI
from pydantic import BaseModel
from detector import check_message, get_verdict
from ai_check import ask_ai

app = FastAPI()


class Message(BaseModel):
    text: str


def combine(rule_verdict, ai_label):
    if rule_verdict == "LIKELY SCAM" or ai_label == "scam":
        return "LIKELY SCAM"
    if rule_verdict.startswith("SUSPICIOUS") or ai_label == "suspicious":
        return "SUSPICIOUS, be careful"
    return "Looks safe"


@app.get("/")
def home():
    return {"message": "Scam Detector API is running"}


@app.post("/check")
def check(msg: Message):
    score, found = check_message(msg.text)
    rule_verdict = get_verdict(score)
    ai = ask_ai(msg.text)
    return {
        "rules": {"score": score, "found": found, "verdict": rule_verdict},
        "ai": ai,
        "final_verdict": combine(rule_verdict, ai["label"]),
    }