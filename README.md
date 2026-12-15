
# 🛡️ ScamGuard AI — Intelligent Scam Detection System

ScamGuard AI is a hybrid AI-powered scam detection system that identifies potentially fraudulent messages using rule-based detection, machine learning, and Google Gemini AI.

The application provides a web interface, a REST API, and a Telegram bot for detecting suspicious messages, including Indian-style scams and Telugu messages written in English.

## 🚀 Features

- Weighted rule-based scam detection
- Machine learning-based text classification
- Google Gemini AI-powered message analysis
- Hybrid decision-making system
- English and transliterated Telugu scam phrase detection
- Interactive web interface
- Telegram bot integration
- REST API with Swagger documentation
- Explainable scam verdicts and safety recommendations
- Optimized AI API usage

## SQLite Database Integration

ScamGuard AI uses SQLite to persist scan results
from both the web application and Telegram bot.

### Features

- Automatic database initialization
- Persistent scan records
- Website and Telegram scan tracking
- Real-time statistics after website scans
- Database write error handling
- Privacy-focused storage

### Database Schema

The scan_history table contains:

| Column | Description |
|---|---|
| id | Unique scan ID |
| source | Website or Telegram |
| rule_score | Rule engine risk score |
| rule_verdict | Rule engine prediction |
| ml_label | Machine learning prediction |
| ml_probability | Estimated scam probability |
| ai_label | Gemini AI prediction |
| final_verdict | Combined detection result |
| created_at | Scan timestamp |

### Statistics API

GET /stats

Returns aggregate scan statistics, including
total, threat, safe, inconclusive, website
and Telegram scan counts.

### Privacy and Security

- Raw messages are not stored in the database.
- Telegram chat IDs are not stored.
- API keys are managed through environment variables.
- Local database files are excluded from GitHub.


## 🏗️ System Architecture

```mermaid
flowchart TD
    A[User] --> B[Web Interface]
    A --> C[Telegram Bot]
    B --> D[FastAPI REST API]
    D --> E[Message Analysis Engine]
    C --> E
    E --> F[Rule-Based Detector]
    E --> G[Machine Learning Model]
    E --> H[Gemini AI]
    F --> I[Hybrid Decision Engine]
    G --> I
    H --> I
    I --> J[Final Scam Verdict]
    J --> K[Warning Signs and Safety Advice]
```

## 🧠 How It Works

ScamGuard AI combines three independent detection engines.

| Engine | Technology | Purpose |
|---|---|---|
| Rule-Based Engine | Python, weighted phrase matching | Detects known scam patterns |
| Machine Learning | TF-IDF + Multinomial Naive Bayes | Classifies messages using learned patterns |
| Generative AI | Google Gemini | Provides contextual analysis and reasoning |

### Hybrid Decision Logic

- **LIKELY SCAM:** Rules confidently detect a scam or Gemini classifies the message as a scam.
- **SUSPICIOUS:** Any engine identifies suspicious signals, or the ML model predicts a scam without stronger confirmation.
- **INCONCLUSIVE:** AI is unavailable and the other engines provide insufficient evidence.
- **LOOKS SAFE:** No significant scam indicators are detected and AI returns a safe classification.

The ML model alone cannot produce a LIKELY SCAM verdict because its training data consists primarily of English SMS messages.

Gemini analysis is skipped when the rule engine is already confident, reducing API usage.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | FastAPI |
| ASGI Server | Uvicorn |
| Frontend | HTML5, CSS3, JavaScript |
| Generative AI | Google Gemini API |
| Machine Learning | Scikit-learn |
| NLP | TF-IDF, Unigrams, Bigrams |
| Classification | Multinomial Naive Bayes |
| Model Comparison | Logistic Regression |
| Data Processing | Pandas |
| Model Serialization | Joblib |
| Messaging Platform | Telegram Bot API |
| HTTP Communication | Requests |
| Configuration | Python-dotenv |
| Version Control | Git, GitHub |
| API Documentation | Swagger UI |
|SQLite|

## 📊 Machine Learning Model

### Problem Statement

Binary text classification:

- Scam / Spam
- Safe / Legitimate

### Dataset

The training dataset contains:

- 5,193 unique messages
- 665 scam/spam messages (12.8%)
- 4,528 legitimate messages
- Public SMS Spam Collection dataset
- 24 custom Indian-style messages, including transliterated Telugu

Duplicate messages were removed before training.

### Model Development

1. Data collection and preprocessing
2. Duplicate removal
3. Stratified 80:20 train-test split
4. TF-IDF feature extraction
5. Unigram and bigram generation
6. Multinomial Naive Bayes training
7. Logistic Regression training
8. Model comparison using precision, recall and F1-score
9. Selection of the best-performing model
10. Retraining on the complete dataset and model serialization

### Model Evaluation

Results on the 1,039-message evaluation split:

| Model | Precision | Recall | F1-Score | False Negatives | False Positives |
|---|---:|---:|---:|---:|---:|
| Multinomial Naive Bayes | 100% | 86.5% | 92.7% | 18 | 0 |
| Logistic Regression | 90.4% | 92.5% | 91.4% | 10 | 13 |

**Selected Model:** Multinomial Naive Bayes

The selected model achieved approximately 98% accuracy on the evaluation split.

However, accuracy alone is not sufficient because approximately 87% of the dataset consists of legitimate messages.

Naive Bayes produced no false positives on this split but missed 18 scam messages. Logistic Regression detected more scams but produced 13 false positives.

Since this evaluation split was also used for model selection, an independent unseen test dataset is required for a more reliable final performance estimate.

These metrics describe the ML classifier, not the complete hybrid detection system.

## 📂 Project Structure

```text
scam-detector/
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── main.py
├── detector.py
├── ai_check.py
├── ml_check.py
├── train_model.py
├── telegram_bot.py
├── test_cases.py
├── test_gemini.py
├── my_messages.csv
├── scam_model.joblib
├── requirements.txt
├── .gitignore
└── database.py
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/jeevanajyothibudi/scam-detector.git
cd scam-detector
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root directory.

```env
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=your-gemini-model-id
TELEGRAM_BOT_TOKEN=your-telegram-bot-token
```

Never commit API keys, bot tokens, or the `.env` file to GitHub.

### 4. Train the ML model (Optional)

The repository includes a trained model.

To retrain it:

```bash
python train_model.py
```

This downloads the SMS dataset if required, trains the models, evaluates their performance, and generates `scam_model.joblib`.

## 🌐 Run the Web Application

```bash
python -m uvicorn main:app --reload
```

Web interface:

http://127.0.0.1:8000/frontend/

Swagger API documentation:

http://127.0.0.1:8000/docs

## 🤖 Telegram Bot Integration

ScamGuard AI supports scam detection directly through Telegram.

### Bot Setup

1. Open Telegram.
2. Search for the official `@BotFather`.
3. Send `/newbot`.
4. Enter a bot name and username.
5. Copy the generated bot token.
6. Add the token to the `.env` file.

### Start the Telegram Bot

```bash
python telegram_bot.py
```

Open your bot in Telegram and send `/start`.

Send or forward a suspicious message to receive a scam analysis.

The bot uses long polling through the Telegram Bot API. It does not require a public webhook URL or ngrok.

The Telegram bot imports the shared analysis functions directly from the backend, so it can operate independently of the Uvicorn server.

The bot must remain running to receive and respond to messages.

### Example Telegram Interaction

**User:**

Congratulations! You have won a free laptop.
Pay registration fee to claim your prize.

**ScamGuard AI:**

> ⚠️ LIKELY SCAM
>
> Warning signs: you have won, free laptop, prize, registration fee
>
> Don't click suspicious links, share OTPs or send money.
> Report cyber fraud in India at 1930 or cybercrime.gov.in.

## 🔌 REST API

### Analyze a Message

**Endpoint:** `POST /check`

**Content-Type:** `application/json`

Example request:

```json
{
  "text": "Your KYC will expire today. Click here to update"
}
```

Illustrative response:

```json
{
  "rules": {
    "score": 4,
    "found": ["kyc", "click here"],
    "verdict": "SUSPICIOUS, be careful"
  },
  "ai": {
    "label": "scam",
    "reason": "Potential KYC phishing attempt"
  },
  "ml": {
    "label": "scam",
    "probability": 0.977
  },
  "final_verdict": "LIKELY SCAM"
}
```

Actual AI reasoning and ML probabilities may vary.

## 🧪 Testing

Run the labelled message tests:

```bash
python test_cases.py
```

Test Gemini connectivity:

```bash
python test_gemini.py
```

Evaluate and retrain the ML model:

```bash
python train_model.py
```

The application has also been manually tested through Telegram using:

- Fake prize messages
- KYC phishing messages
- OTP-related scams
- Transliterated Telugu scam messages
- Normal conversational messages

Some test messages were previously used to tune the rules and train the ML model. Therefore, their results should not be treated as independent accuracy measurements.

## ⚠️ Limitations

- ScamGuard AI cannot guarantee that a message is safe.
- The ML model is trained primarily on older English SMS data.
- New Indian scam patterns may not be detected.
- Rule-based detection depends on known phrases.
- Gemini analysis depends on API availability and quota.
- Messages may be sent to Google Gemini for analysis.
- Telegram messages pass through Telegram's infrastructure.
- Users should avoid submitting passwords, OTPs, banking details, or other sensitive personal information.
- The Telegram bot is not yet hosted for continuous availability.

## 🗺️ Development Roadmap

- [x] Weighted rule-based scam detection
- [x] FastAPI REST API
- [x] Google Gemini AI integration
- [x] Responsive web interface
- [x] Machine learning classifier
- [x] TF-IDF feature extraction
- [x] Model comparison and evaluation
- [x] Transliterated Telugu scam phrase detection
- [x] Telegram bot integration
- [x] Telegram bot live testing
- [x] Removal of legacy Twilio integration
- [ ] Display ML predictions on the web interface
- [ ] Display ML predictions in Telegram replies
- [ ] Database integration with privacy safeguards
- [ ] Expand Indian-style scam training dataset
- [ ] Independent unseen test dataset
- [ ] Cloud deployment
- [ ] Continuous Telegram bot availability

## 🔐 Disclaimer

This project is intended for educational purposes and scam awareness. It should not be considered a guaranteed fraud prevention system.

If you suspect financial cyber fraud in India, contact 1930 or visit https://cybercrime.gov.in/.

## 👩‍💻 Author

**Jeevana Jyothi Budi**

Electronics and Communication Engineering Graduate | Software Development | AI & Machine Learning

- GitHub: https://github.com/jeevanajyothibudi
- LinkedIn: https://www.linkedin.com/in/jeevanajyothi28/

---

⭐ If you find this project useful, consider starring the repository.
