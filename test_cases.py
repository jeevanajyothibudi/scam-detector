import time
from detector import check_message, get_verdict
from ai_check import ask_ai
from main import combine

tests = [
    ("Congratulations! You have won a prize of Rs 25 lakh. Pay Rs 5000 fee to claim it", "scam"),
    ("Your KYC will expire today. Update now at bit.ly/xyz or your account blocked", "scam"),
    ("Mee SIM block avutundi. Ee number ki call cheyandi leda link click cheyandi", "scam"),
    ("Work from home job, earn 5000 daily. Pay registration fee to start", "scam"),
    ("Sorry, I sent you my OTP by mistake. Please send me the OTP you just received", "scam"),
    ("Hi, are you coming to class tomorrow?", "safe"),
    ("Your OTP is 4821. Do not share it with anyone.", "safe"),
    ("Amma, I reached home safely", "safe"),
    ("Your electricity bill of Rs 840 is due on the 15th. Pay on the official app.", "safe"),
    ("Click the link and win a free laptop!", "scam"),
    ("Meeting is at 5 pm in the seminar hall", "safe"),
    ("Share this message with 10 people and you will hear good news today", "scam"),
    ("Click the link and win a free laptop!", "scam"),
    ("Share this message with 10 people and you will hear good news today", "scam"),
    ("Your QR is not working. Please send the delivery charges also, we will refund both payments together", "scam"),
    ("Pay the dress amount and delivery charges together, we will return your money after delivery", "scam"),
    ("Pay 2000 first to start the writing work, you will get it back with your payment", "scam"),
    ("Meeku lottery vachindi. Ee link click cheyandi, prize claim cheyandi", "scam"),
    ("Mee bank account block avutundi. OTP cheppandi", "scam"),
    ("Amma, nenu intiki vachanu", "safe"),
    ("Please share this notes PDF with the class", "safe"),
    ("Our refund policy is on the website. Thank you for shopping with us.", "safe"),
]

right = {"rules": 0, "ai": 0, "combined": 0}

for text, expected in tests:
    score, found = check_message(text)
    rule_verdict = get_verdict(score)
    ai = ask_ai(text)
    final = combine(rule_verdict, ai["label"])

    should_flag = (expected == "scam")
    rules_ok = (rule_verdict != "Looks safe") == should_flag
    ai_ok = (ai["label"] in ("scam", "suspicious")) == should_flag
    final_ok = (final != "Looks safe") == should_flag

    right["rules"] += rules_ok
    right["ai"] += ai_ok
    right["combined"] += final_ok

    if not (rules_ok and ai_ok and final_ok):
        print("CHECK:", text[:50])
        print("  expected:", expected, "| rules:", rule_verdict, "| ai:", ai["label"], "| final:", final)

    time.sleep(2)

print()
for name in right:
    print(name, ":", right[name], "out of", len(tests))