signals = {
    "lottery" : 3,
    "urgent" : 2,
    "share your otp":5,
    "send otp":5,
    "click here" : 2,
    "kyc" : 2,
    "account blocked":3, 
    "prize" : 3,
    "send money" :3,
    "registration fee": 4,
"work from home": 2,
"send me the otp": 5,
"will be disabled": 3,
"bit.ly": 2,
}
def check_message(text):
    text = text.lower()
    score = 0
    found = []
    for word in signals:
        if word in text:
            score += signals[word]
            found.append(word)
    return score, found


def get_verdict(score):
    if score >= 5:
        return "LIKELY SCAM"
    elif score >= 2:
        return "SUSPICIOUS, be careful"
    else:
        return "Looks safe"


if __name__ == "__main__":
    while True:
        message = input("Paste a message (or type quit): ")
        if message.lower() == "quit":
            break
        score, found = check_message(message)
        print("Found:", found)
        print("Score:", score)
        print("Verdict:", get_verdict(score))
        print("-" * 30)