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

# Load unseen testing dataset
data = pd.read_csv("unseen_messages.csv")

# Load training datasets
sms = pd.read_csv(
    "sms.tsv",
    sep="\t",
    header=None,
    names=["label", "text"]
)

mine = pd.read_csv("my_messages.csv")

# Check for duplicate messages in training data
training_texts = set(
    pd.concat([sms["text"], mine["text"]])
    .str.lower()
    .str.strip()
)

duplicates = data[
    data["text"].str.lower().str.strip().isin(training_texts)
]

if not duplicates.empty:
    print("Training data overlap detected!")
    print(duplicates)
    raise SystemExit("Remove overlapping messages before testing.")

print("No exact training data overlap detected.")

actual = []
predicted = []

# Test each message
for _, row in data.iterrows():
    text = row["text"]
    expected = row["label"]

    result = ml_predict(text)

    if result["label"] == "unavailable":
        raise SystemExit("ML model is unavailable.")

    prediction = (
        "scam"
        if result["label"] in ("scam", "suspicious")
        else "ham"
    )

    actual.append(expected)
    predicted.append(prediction)

    if expected != prediction:
        print("\nIncorrect Prediction")
        print("Message:", text)
        print("Actual:", expected)
        print("Predicted:", prediction)
        print("Scam probability:", result["probability"])

# Calculate performance metrics
print("\n===== ML EVALUATION RESULTS =====")

print("Total Messages:", len(actual))

print("Accuracy:",
      round(accuracy_score(actual, predicted) * 100, 2), "%")

print("Precision:",
      round(precision_score(
          actual, predicted, pos_label="scam",
          zero_division=0
      ) * 100, 2), "%")

print("Recall:",
      round(recall_score(
          actual, predicted, pos_label="scam",
          zero_division=0
      ) * 100, 2), "%")

print("F1 Score:",
      round(f1_score(
          actual, predicted, pos_label="scam",
          zero_division=0
      ) * 100, 2), "%")

print("\nConfusion Matrix:")
print(confusion_matrix(
    actual, predicted, labels=["ham", "scam"]
))

print("\nClassification Report:")
print(classification_report(
    actual, predicted, zero_division=0
))