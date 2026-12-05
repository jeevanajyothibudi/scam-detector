from fastapi import FastAPI
from pydantic import BaseModel
from detector import check_message, get_verdict

app = FastAPI()


class Message(BaseModel):
    text: str


@app.get("/")
def home():
    return {"message": "Scam Detector API is running"}


@app.post("/check")
def check(msg: Message):
    score, found = check_message(msg.text)
    return {"score": score, "found": found, "verdict": get_verdict(score)}