# Scam Detector

A FastAPI service that checks a message for scam signals using a weighted rule engine plus a Gemini AI second opinion. It works through a web page, a JSON API, and a WhatsApp bot (Twilio sandbox).

## Features
- Rule engine with weighted scam phrases, including Telugu written in English letters
- Gemini AI second opinion. If the AI is unavailable, the result is marked inconclusive, never "safe"
- Web page at /frontend
- POST /check (JSON) and POST /whatsapp (Twilio webhook)

## Setup
    pip install -r requirements.txt

Copy `.env.example` to `.env` and fill in your own Gemini key and model id. Never commit `.env`.

## Run
    python -m uvicorn main:app --reload

Open http://127.0.0.1:8000/frontend/ or http://127.0.0.1:8000/docs

## Example
POST /check with:

    {"text": "URGENT! Your account blocked, click here to update KYC"}

## Limitations
- This tool can make mistakes and cannot guarantee a message is safe
- Rule matching is based on exact phrases, so new wording can be missed
- Messages may be sent to Google Gemini for analysis

## Roadmap
- [x] Rule-based detector
- [x] FastAPI endpoint
- [x] AI second opinion with an LLM
- [x] Web frontend
- [x] WhatsApp integration (sandbox)
- [ ] Database for results
- [ ] Larger labelled test set with a measured accuracy