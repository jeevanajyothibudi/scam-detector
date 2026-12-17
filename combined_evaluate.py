import time
import pandas as pd

from main import analyze

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

# ==========================================
# LOAD TEST DATASET
# ==========================================

data = pd.read_csv("independent_test.csv")

# Initially test 5 scams and 5 genuine messages
scams = data[data["label"] == "scam"].sample(
    n=5, random_state=42
)

genuine = data[data["label"] == "ham"].sample(
    n=5, random_state=42
)

test_data = pd.concat(
    [scams, genuine],
    ignore_index=True
)

results = []

# ==========================================
# RUN COMBINED ANALYSIS
# ==========================================

for index, row in test_data.iterrows():

    text = row["text"]
    actual = row["label"]

    print(f"\nTesting message {index + 1}/{len(test_data)}")

    result = analyze(text)

    rules = result["rules"]
    ai = result["ai"]
    ml = result["ml"]
    final = result["final_verdict"]

    if final == "LIKELY SCAM" or final.startswith("SUSPICIOUS"):
        predicted = "scam"

    elif final == "Looks safe":
        predicted = "ham"

    else:
        predicted = "inconclusive"

    results.append({
        "message": text,
        "actual": actual,
        "rule_verdict": rules["verdict"],
        "rule_score": rules["score"],
        "ai_label": ai["label"],
        "ml_label": ml["label"],
        "ml_score": ml["probability"],
        "final_verdict": final,
        "predicted": predicted,
        "correct": predicted == actual
    })

    print("Actual:", actual)
    print("Rules:", rules["verdict"])
    print("AI:", ai["label"])
    print("ML:", ml["label"])
    print("Final:", final)

    # Pause between Gemini requests
    if ai["label"] != "skipped":
        time.sleep(3)

# ==========================================
# SAVE RESULTS
# ==========================================

df = pd.DataFrame(results)

df.to_csv(
    "combined_results.csv",
    index=False
)

# Separate inconclusive predictions
valid = df[df["predicted"] != "inconclusive"]

incorrect = valid[valid["actual"] != valid["predicted"]]

incorrect.to_csv(
    "combined_incorrect.csv",
    index=False
)

# ==========================================
# PERFORMANCE METRICS
# ==========================================

print("\n===== COMBINED ENGINE RESULTS =====")

print("Total messages:", len(df))
print("Evaluated predictions:", len(valid))
print("Correct predictions:", len(valid) - len(incorrect))
print("Incorrect predictions:", len(incorrect))
print("Inconclusive:", len(df) - len(valid))

print("\n===== AI STATUS =====")

print(df["ai_label"].value_counts())

if not valid.empty:

    actual = valid["actual"]
    predicted = valid["predicted"]

    accuracy = accuracy_score(actual, predicted)

    precision = precision_score(
        actual, predicted,
        pos_label="scam",
        zero_division=0
    )

    recall = recall_score(
        actual, predicted,
        pos_label="scam",
        zero_division=0
    )

    f1 = f1_score(
        actual, predicted,
        pos_label="scam",
        zero_division=0
    )

    matrix = confusion_matrix(
        actual,
        predicted,
        labels=["ham", "scam"]
    )

    tn, fp, fn, tp = matrix.ravel()

    print("\n===== PERFORMANCE =====")

    print(f"Accuracy: {accuracy:.2%}")
    print(f"Precision: {precision:.2%}")
    print(f"Recall: {recall:.2%}")
    print(f"F1 Score: {f1:.2%}")

    print("\nConfusion Matrix:")
    print(matrix)

    print("\nDetected scams:", tp)
    print("Correct genuine messages:", tn)
    print("Missed scams:", fn)
    print("False alarms:", fp)

    print(
        f"Coverage: {len(valid) / len(df):.2%}"
    )

print("\nResults saved successfully!")