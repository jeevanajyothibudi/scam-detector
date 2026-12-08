
import os
import time
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = os.getenv("GEMINI_MODEL")

for attempt in range(1, 4):

    try:
        print(f"\nAttempt {attempt}/3")

        response = client.models.generate_content(
            model=model,
            contents="Reply with exactly: Gemini connection successful"
        )

        print("\nSUCCESS!")
        print(response.text)
        break

    except Exception as e:
        print(type(e).__name__, str(e)[:300])

        if attempt < 3:
            delay = 2 ** attempt
            print(f"Retrying in {delay} seconds...")
            time.sleep(delay)
        else:
            print("\nGemini is still unavailable.")
