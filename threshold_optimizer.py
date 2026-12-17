import pandas as pd
import joblib

from sklearn.base import clone
from sklearn.model_selection import (
    StratifiedKFold,
    cross_val_predict
)

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

# Load training datasets
sms = pd.read_csv(
    "sms.tsv",
    sep="\t",
    header=None,
    names=["label", "text"]
)

mine = pd.read_csv("my_messages.csv")

data = pd.concat(
    [sms, mine],
    ignore_index=True
)

data = data.dropna(subset=["text", "label"])
data = data.drop_duplicates(subset="text")

X = data["text"]

y = data["label"].map({
    "ham": 0,
    "spam": 1,
    "scam": 1
})

if y.isna().any():
    raise ValueError("Invalid labels found.")

# Load V2 model configuration
model = clone(joblib.load("scam_model_v2.joblib"))

# Five-fold cross-validation
cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

print("Running cross-validation...")

probabilities = cross_val_predict(
    model,
    X,
    y,
    cv=cv,
    method="predict_proba"
)[:, 1]

results = []

# Test different thresholds
for value in range(30, 81, 5):

    threshold = value / 100

    predictions = (
        probabilities >= threshold
    ).astype(int)

    accuracy = accuracy_score(y, predictions)

    precision = precision_score(
        y, predictions, zero_division=0
    )

    recall = recall_score(
        y, predictions, zero_division=0
    )

    f1 = f1_score(
        y, predictions, zero_division=0
    )

    tn, fp, fn, tp = confusion_matrix(
        y, predictions,
        labels=[0, 1]
    ).ravel()

    results.append({
        "Threshold": threshold,
        "Accuracy": round(accuracy * 100, 2),
        "Precision": round(precision * 100, 2),
        "Recall": round(recall * 100, 2),
        "F1": round(f1 * 100, 2),
        "Missed": fn,
        "False_Alarms": fp
    })

results = pd.DataFrame(results)

print("\n===== THRESHOLD COMPARISON =====\n")

print(results.to_string(index=False))

# Best threshold by F1 score
best = results.loc[results["F1"].idxmax()]

print("\n===== BEST F1 THRESHOLD =====")
print(best)

# Prefer high recall for scam detection
high_recall = results[results["Recall"] >= 95]

if not high_recall.empty:

    recommended = high_recall.loc[
        high_recall["Precision"].idxmax()
    ]

    print("\n===== HIGH RECALL OPTION =====")
    print(recommended)

results.to_csv(
    "threshold_results.csv",
    index=False
)

print("\nResults saved successfully!")