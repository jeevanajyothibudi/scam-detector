import re

# ==========================================
# SCAM DETECTION SIGNALS
# ==========================================

signals = {
    # Money and prizes
    "first to start": 3,
    "get it back": 2,
    "lottery": 3,
    "you have won": 3,
    "win a free": 3,
    "free laptop": 3,
    "prize": 3,
    "send money": 3,

    # OTP, KYC and accounts
    "share your otp": 5,
    "send otp": 5,
    "send me the otp": 5,
    "kyc": 2,
    "account blocked": 3,
    "will be disabled": 3,

    # Links and urgency
    "urgent": 2,
    "click here": 2,
    "click the link": 2,
    "bit.ly": 2,

    # Chain messages
    "share this message": 2,
    "10 people": 2,

    # Payment and refund scams
    "registration fee": 4,
    "work from home": 2,
    "pay first": 3,
    "pay to start": 3,
    "pay both together": 3,
    "will return your money": 3,
    "we will refund": 3,
    "refund both": 3,
    "refundable": 2,
    "security deposit": 2,
    "delivery charges": 2,
    "send qr": 2,

    # Telugu in English letters
    "lottery vachindi": 3,
    "otp cheppandi": 4,
    "link click cheyandi": 3,
    "block avutundi": 3,
    "refund chestham": 3,
    "delivery charges kuda": 2,

        # Investment scam indicators
    "double your money": 3,
    "triple your money": 4,
    "guaranteed returns": 2,
    "guaranteed daily profits": 3,
    "risk free investment": 3,

    # Transliterated Telugu investment scams
    "paisalu pedithe": 2,
    "moodu retlu": 3,
    "dabbu double": 3,
    "double chesi istham": 3,
}


# ==========================================
# OTP SAFETY ADVICE DETECTION
# ==========================================

def is_otp_safety_advice(text):

    pattern = (
        r"(?:never|do not|don't|don’t)\s+"
        r"(?:share|send|disclose)\s+"
        r"(?:your\s+)?otp"
        r"(?:\s+(?:with|to)\s+anyone)?"
        r"[.!]*"
    )

    return bool(
        re.fullmatch(
            pattern,
            text.strip(),
            flags=re.IGNORECASE
        )
    )

def is_general_safety_advice(text):

    pattern = (
        r"(?:please\s+)?"
        r"(?:never|do not|don't|don’t)\s+"
        r"(?:send money|share your otp|send otp|"
        r"share your password|trust advertisements)"
        r"[^.!?\n]*[.!]?"
    )

    return bool(
        re.fullmatch(
            pattern,
            text.strip(),
            flags=re.IGNORECASE
        )
    )


def check_message(text):

    text = text.lower().strip()

    score = 0
    found = []

    otp_advice = is_otp_safety_advice(text)
    general_advice = is_general_safety_advice(text)

    for word, weight in signals.items():

        pattern = r"\b" + re.escape(word) + r"\b"

        if re.search(pattern, text):

            if otp_advice and word in (
                "share your otp",
                "send otp"
            ):
                continue

            if general_advice and word in (
                "send money",
                "share your otp",
                "send otp",
                "guaranteed daily profits"
            ):
                continue

            score += weight
            found.append(word)

    return score, found

# ==========================================
# VERDICT GENERATION
# ==========================================

def get_verdict(score):

    if score >= 5:
        return "LIKELY SCAM"

    elif score >= 2:
        return "SUSPICIOUS, be careful"

    else:
        return "Looks safe"


# ==========================================
# MANUAL TESTING
# ==========================================

if __name__ == "__main__":

    print("===== ScamGuard Rule Engine =====")

    while True:

        message = input(
            "\nPaste a message (or type quit): "
        )

        if message.lower() == "quit":
            break

        score, found = check_message(message)

        print("Safety Advice:", is_otp_safety_advice(message))
        print("Found:", found)
        print("Score:", score)
        print("Verdict:", get_verdict(score))
        print("-" * 40)