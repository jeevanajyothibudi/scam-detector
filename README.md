# Scam Detector

A FastAPI service that checks a message for common scam signals and returns a score, the reasons, and a verdict.

## How it works
- `detector.py` holds the scam signals (weighted phrases) and the scoring logic
- `main.py` exposes it as an API with `POST /check`

## Run it
    pip install -r requirements.txt
    python -m uvicorn main:app --reload

Then open http://127.0.0.1:8000/docs and try `POST /check` with:

    {"text": "URGENT! Your account blocked, click here to update KYC"}

## Roadmap
- [x] Rule-based detector
- [x] FastAPI endpoint
- [ ] AI second opinion with an LLM
- [ ] WhatsApp integration
- [ ] Database for results
