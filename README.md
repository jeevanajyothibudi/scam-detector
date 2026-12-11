# Scam Detector

A FastAPI service that checks a message for scam signals using a weighted rule engine plus a Gemini AI second opinion. It has a web page, a JSON API, and a WhatsApp webhook (Twilio sandbox).

## Features
- Rule engine with weighted scam phrases, including Telugu written in English letters
- Gemini AI second opinion. If the AI is unavailable, the result is marked inconclusive, never "safe"
- The AI is skipped when the rules are already confident, which saves API quota
- Web page at `/frontend`
- `POST /check` (JSON) and `POST /whatsapp` (Twilio webhook)

## Setup
    pip install -r requirements.txt

Copy `.env.example` to `.env` and fill in your own values. Never commit `.env`.

    GEMINI_API_KEY=your-key-here
    GEMINI_MODEL=your-model-id-here
    TWILIO_ACCOUNT_SID=your-account-sid
    TWILIO_AUTH_TOKEN=your-auth-token
    TWILIO_WHATSAPP_FROM=whatsapp:+your-sandbox-number

## Run
    python -m uvicorn main:app --reload

Open http://127.0.0.1:8000/frontend/ or http://127.0.0.1:8000/docs

## Example
`POST /check` with:

    {"text": "URGENT! Your account blocked, click here to update KYC"}

## Testing
`test_cases.py` runs a labelled set of made-up messages through the rules, the AI, and the combined verdict. The rule phrases were tuned after seeing these messages, so the rule score is optimistic. A fair accuracy number needs a fresh set of unseen messages.

## WhatsApp status
- Working: the Twilio sandbox forwards incoming messages to `/whatsapp`, and the app generates the verdict
- Not working: sending the reply back. The Twilio trial only sends fixed sample templates, and custom reply text needs a paid plan
- Next option: move the messaging layer to another provider, such as Meta WhatsApp Cloud API or a Telegram bot. The detection logic stays unchanged

## Limitations
- This tool can make mistakes and cannot guarantee a message is safe
- Rule matching is based on exact phrases, so new wording can be missed
- Messages may be sent to Google Gemini for analysis
- The `/whatsapp` endpoint does not yet verify that requests come from Twilio

## Roadmap
- [x] Rule-based detector
- [x] FastAPI endpoint
- [x] AI second opinion with an LLM
- [x] Web frontend
- [x] WhatsApp webhook receives messages (Twilio sandbox)
- [ ] WhatsApp or Telegram replies
- [ ] Verify Twilio request signatures
- [ ] Database for results
- [ ] Larger labelled test set with a measured accuracy
