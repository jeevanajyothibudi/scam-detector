import pandas as pd
from ml_check import ml_predict
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

# Load datasets
data = pd.read_csv("independent_test.csv")
train = pd.read_csv("my_messages.csv")
previous = pd.read_csv("unseen_messages.csv")

sms = pd.read_csv(
    "sms.tsv",
    sep="\t",
    header=None,
    names=["label", "text"]
)

# Validate test dataset
if len(data) != 100:
    raise SystemExit("Expected 100 test messages.")

if data.isnull().any().any():
    raise SystemExit("Missing values detected.")

if data["label"].value_counts().to_dict() != {
    "scam": 50,
    "ham": 50
}:
    raise SystemExit("Invalid label distribution.")


# Normalize messages for overlap detection
def normalize(series):
    return (
        series.str.lower()
        .str.replace(r"[^\w\s]", "", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


existing = pd.concat([
    train["text"],
    previous["text"],
    sms["text"]
])

existing_texts = set(normalize(existing))
test_texts = normalize(data["text"])

if test_texts.duplicated().any():
    raise SystemExit("Duplicate test messages detected.")

overlap = data[test_texts.isin(existing_texts)]

if not overlap.empty:
    print(overlap)
    raise SystemExit("Dataset overlap detected.")

print("Dataset validation successful!")
print("No normalized exact overlap detected.")

actual = []
predicted = []
results = []

# Evaluate each message
for _, row in data.iterrows():

    text = row["text"]
    expected = row["label"]

    result = ml_predict(text)

    if result["label"] == "unavailable":
        raise SystemExit("ML model unavailable.")

    prediction = (
        "scam"
        if result["label"] in ("scam", "suspicious")
        else "ham"
    )

    actual.append(expected)
    predicted.append(prediction)

    results.append({
        "message": text,
        "actual": expected,
        "predicted": prediction,
        "probability": result["probability"],
        "correct": expected == prediction
    })


# Save evaluation results
results_df = pd.DataFrame(results)

results_df.to_csv(
    "independent_results.csv",
    index=False
)

incorrect = results_df[~results_df["correct"]]

incorrect.to_csv(
    "incorrect_predictions.csv",
    index=False
)

# Calculate metrics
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

print("\n===== SCAMGUARD AI EVALUATION =====")

print("Total Messages:", len(actual))
print("Correct Predictions:", tp + tn)
print("Incorrect Predictions:", fp + fn)

print(f"\nAccuracy: {accuracy:.2%}")
print(f"Precision: {precision:.2%}")
print(f"Recall: {recall:.2%}")
print(f"F1 Score: {f1:.2%}")

print("\n===== CONFUSION MATRIX =====")
print(matrix)

print("\nCorrectly detected scams:", tp)
print("Correctly detected genuine messages:", tn)
print("False alarms:", fp)
print("Missed scams:", fn)

print("\n===== CLASSIFICATION REPORT =====")

print(classification_report(
    actual,
    predicted,
    zero_division=0
))

print("\nResults saved successfully!")