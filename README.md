# 🛡️ ScamGuard AI

ScamGuard AI checks suspicious messages through a web app, a FastAPI endpoint or a Telegram bot. It combines weighted rules, a local text classifier and Google Gemini. The examples include Indian payment and recruitment scams, English messages and Telugu written in Latin script.

Try comparing **“Never share your OTP with anyone”** with **“Share your OTP immediately.”** The first is safety advice. The second asks for a secret. The rules distinguish these cases even though both contain the same phrase.

## Run locally

Use a Python virtual environment. In Windows PowerShell, run

```powershell
git clone https://github.com/jeevanajyothibudi/scam-detector.git
cd scam-detector
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a local `.env` file in the project root. Keep credentials out of Git.

```dotenv
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=your-gemini-model-id
TELEGRAM_BOT_TOKEN=
DATABASE_URL=
```

Set both Gemini variables for contextual analysis. Add a bot token for Telegram. Leave `DATABASE_URL` blank for local SQLite or set it to a Neon PostgreSQL connection string. A configured but unreachable database can interrupt startup.

The app loads `scam_model_v2.joblib` at startup. Only load trusted model files. If loading fails, check the terminal and the ML status in the response.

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

## API and privacy

| Endpoint | Purpose |
| --- | --- |
| `GET /` | Check whether the API is running |
| `POST /check` | Submit a message and get rules, AI, ML and the final verdict |
| `GET /stats` | View aggregate scan counts by outcome and source |

Try this request body in Swagger under **POST /check**.

```json
{"text": "Never share your OTP with anyone"}
```

The website and Telegram bot display the ML prediction alongside the final verdict. The scan history table stores the source, scores, labels, verdicts and timestamp. It omits the original message. Gemini may receive the message for analysis, and Telegram handles messages submitted through the bot. Use fictional examples and omit passwords, real OTPs and financial details.

## How the verdict works

1. [detector.py](detector.py) scores phrases. A score of 5 or more produces **LIKELY SCAM** and skips Gemini.
2. [ai_check.py](ai_check.py) asks Gemini about other messages. A scam verdict from Gemini also produces **LIKELY SCAM**.
3. [ml_check.py](ml_check.py) uses logistic regression with word TF-IDF (1–2 grams) and character TF-IDF (3–5 grams). Scores from 0.45 up to 0.80 trigger a suspicious label. Scores of 0.80 or higher trigger the ML scam label. These scores are model outputs, not verified odds of fraud.
4. [main.py](main.py) combines the results. An ML warning alone produces **SUSPICIOUS**. Recognized standalone OTP advice can receive **Looks safe** when rules are clear, Gemini says safe and ML says suspicious. Additional instructions fall outside this exception. If Gemini is unavailable and no warning fires, the result is **INCONCLUSIVE**.

## Evaluation

The training run used 5,493 distinct messages from the [SMS spam collection](https://github.com/justmarkham/pycon-2016-tutorial/blob/master/data/sms.tsv) and 324 custom examples. The positive training class includes both spam and scams.

The following results are from the same 100 synthetic challenge messages, with 50 scams and 50 genuine examples. Both models used a 0.45 warning threshold. Suspicious and scam labels both count as warnings.

| ML model | Accuracy | Precision | Recall | F1 | Missed scams | False alarms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| V1 · Word TF-IDF + Naive Bayes | 84% | 84% | 84% | 84% | 8 | 8 |
| V2 · Hybrid TF-IDF + Logistic Regression | 88% | 81.67% | 98% | 89.09% | 1 | 11 |

V2 caught seven more scams and flagged three more genuine messages. The challenge set informed development, so these figures describe a synthetic benchmark. Real-world accuracy remains unverified.

In a separate **10-message combined-engine pilot**, the app caught all five scams and flagged two of five genuine messages. Gemini was unavailable once. This small run does not establish overall performance.

### Reproduce the checks

Run scripts from the project root. If `sms.tsv` is missing, `python train_model.py` downloads it and rebuilds V1. Training scripts overwrite their respective model files.

| Command | Purpose |
| --- | --- |
| `python detector.py` | Try the rules interactively |
| `python ml_check.py` | Check V2 loading and sample predictions |
| `python evaluate.py` | Run the 20-message regression set |
| `python independent_evaluate.py` | Evaluate the active ML model on the synthetic challenge set |
| `python compare_models.py` | Compare V1 and V2 on the same messages |
| `python combined_evaluate.py` | Run the 10-message pilot using the shared analysis function. This can consume Gemini quota |
| `python train_model_v2.py` | Compare four pipelines by validation F1 and refit the winner on all training data |
| `python threshold_optimizer.py` | Compare warning thresholds using five-fold cross-validation |

Restart the web and bot processes after retraining. The current threshold prioritizes recall. False alarms can occur on financial notifications and conversations about fraud.

## Remaining work

- Evaluate the combined system on independently sourced, anonymized messages.
- Deploy the API and keep the Telegram polling process running continuously.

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
