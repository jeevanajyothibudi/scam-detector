# Scam Detector (ScamGuard AI)

A FastAPI service that checks a message for scam signals using three independent engines: a weighted rule engine, a trained machine learning classifier, and a Gemini AI second opinion. It has a web page, a JSON API, and a WhatsApp webhook (Twilio sandbox).

## How it works

| Engine | What it is | Role |
|---|---|---|
| Rules (`detector.py`) | Weighted scam phrases, including Telugu written in English letters | Fast, explainable, catches known patterns |
| ML model (`ml_check.py`) | TF-IDF + Naive Bayes classifier trained in scikit-learn | Learns patterns from labelled data, returns a scam probability |
| AI (`ai_check.py`) | Gemini LLM prompt | Second opinion with a short reason |

`main.py` combines the three verdicts:
- Rules say LIKELY SCAM, or the AI says scam: **LIKELY SCAM**
- Any engine (rules, AI or ML) says suspicious, or the ML says scam: **SUSPICIOUS**
- If the AI is unavailable, the result is marked inconclusive, never "safe"
- The ML model alone cannot return LIKELY SCAM, because it was trained mostly on English SMS data and can be wrong on Indian messages

The AI call is skipped when the rules are already confident, which saves API quota.

## Machine learning model

**Task:** binary text classification (scam/spam vs safe).

**Data:** 5,193 unique messages after removing duplicates: the public SMS Spam Collection plus 24 of my own made-up Indian-style messages (`my_messages.csv`, including Telugu written in English letters). 665 messages (12.8%) are scam/spam, so the classes are imbalanced.

**Method:**
1. Split 80% train / 20% test (1,039 test messages), stratified so both parts keep the same scam ratio
2. TF-IDF features with unigrams and bigrams
3. Compared Multinomial Naive Bayes and Logistic Regression
4. Picked the best model by F1 score, then refit it on all data and saved it as `scam_model.joblib`

**Results on the held-out test set:**

| Model | Precision | Recall | F1 | Missed scams (FN) | False alarms (FP) |
|---|---|---|---|---|---|
| Naive Bayes (selected) | 1.000 | 0.865 | 0.927 | 18 | 0 |
| Logistic Regression | 0.904 | 0.925 | 0.914 | 10 | 13 |

Accuracy alone would be misleading here (about 98%), because 87% of the messages are safe. Precision, recall and F1 on the scam class show the real tradeoff: Naive Bayes raised no false alarms but missed 18 scams, while Logistic Regression caught more scams but wrongly flagged 13 safe messages.

**Retrain:**

    python train_model.py

This downloads the SMS dataset on the first run and writes a new `scam_model.joblib`.

## Features
- Rule engine with weighted scam phrases, including Telugu written in English letters
- Trained ML classifier (TF-IDF + Naive Bayes) with a scam probability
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

Then train the model once (or keep the included `scam_model.joblib`):

    python train_model.py

## Run
    python -m uvicorn main:app --reload

Open http://127.0.0.1:8000/frontend/ or http://127.0.0.1:8000/docs

## Example
`POST /check` with:

    {"text": "Your KYC will expire today. Click here to update"}

Response:

    {
      "rules": {"score": 4, "found": ["kyc", "click here"], "verdict": "SUSPICIOUS, be careful"},
      "ai": {"label": "scam", "reason": "..."},
      "ml": {"label": "scam", "probability": 0.977},
      "final_verdict": "LIKELY SCAM"
    }

## Testing
- `train_model.py` reports precision, recall, F1 and a confusion matrix on a held-out test set (see the results above)
- `test_cases.py` runs a labelled set of made-up messages through the rules, the AI, and the combined verdict. The rule phrases were tuned after seeing these messages, and these messages are now also in the ML training data, so these scores are optimistic. A fair accuracy number needs a fresh set of unseen Indian-style messages

## WhatsApp status
- Working: the Twilio sandbox forwards incoming messages to `/whatsapp`, and the app generates the verdict
- Not working: sending the reply back. The Twilio trial only sends fixed sample templates, and custom reply text needs a paid plan
- Next option: move the messaging layer to another provider, such as Meta WhatsApp Cloud API or a Telegram bot. The detection logic stays unchanged

## Limitations
- This tool can make mistakes and cannot guarantee a message is safe
- The ML model is trained mostly on English SMS spam from the 2000s, with only a small set of Indian-style messages, so it can miss newer Indian scams (UPI, KYC, Telugu in English letters)
- The ML recall on the test set is 86.5%, so about 1 in 7 scam/spam messages is missed by the model alone
- Rule matching is based on exact phrases, so new wording can be missed
- Messages may be sent to Google Gemini for analysis
- The `/whatsapp` endpoint does not yet verify that requests come from Twilio

## Roadmap
- [x] Rule-based detector
- [x] FastAPI endpoint
- [x] AI second opinion with an LLM
- [x] Web frontend
- [x] WhatsApp webhook receives messages (Twilio sandbox)
- [x] Trained ML classifier with precision, recall and F1 on a held-out test set
- [ ] Larger set of real Indian-style scam messages for training
- [ ] Separate unseen test set for a fair accuracy number
- [ ] Show the ML result on the web page
- [ ] WhatsApp or Telegram replies
- [ ] Verify Twilio request signatures
- [ ] Database for results