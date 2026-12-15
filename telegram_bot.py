"""Telegram bot for ScamGuard AI.

Uses long polling, so you do NOT need ngrok or a public URL.
It reuses analyze() and make_reply() from main.py.

Run (in a second terminal):  python telegram_bot.py
"""
import os
import time
import requests
from dotenv import load_dotenv
from main import analyze, make_reply
from database import safe_save_scan

load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
API = f"https://api.telegram.org/bot{TOKEN}"

WELCOME = (
    "Hi! I am ScamGuard AI.\n"
    "Forward or paste any suspicious message and I will check it for scam signs.\n"
    "I can make mistakes, so never share OTPs, PINs or passwords."
)


def build_reply(text):
    """Pure logic (no network): message text in, reply text out."""
    text = (text or "").strip()
    if not text:
        return "Please send me a text message to check."
    if text.startswith("/start") or text.startswith("/help"):
        return WELCOME
    result = analyze(text[:4000])
    safe_save_scan(result, source="telegram")
    return make_reply(result)


def send(chat_id, text):
    requests.post(f"{API}/sendMessage",
                  json={"chat_id": chat_id, "text": text[:4000]}, timeout=20)


def main():
    if not TOKEN:
        raise SystemExit("TELEGRAM_BOT_TOKEN is missing in your .env file")
    print("ScamGuard bot is running. Press Ctrl+C to stop.")
    offset = None
    while True:
        try:
            r = requests.get(f"{API}/getUpdates",
                             params={"timeout": 30, "offset": offset},
                             timeout=40)
            for update in r.json().get("result", []):
                offset = update["update_id"] + 1
                msg = update.get("message")
                if not msg:
                    continue
                reply = build_reply(msg.get("text"))
                send(msg["chat"]["id"], reply)
        except KeyboardInterrupt:
            print("Stopped.")
            break
        except Exception as e:
            print("Error:", type(e).__name__)
            time.sleep(3)


if __name__ == "__main__":
    main()