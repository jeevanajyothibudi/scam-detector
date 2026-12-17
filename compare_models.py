import pandas as pd
import joblib

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

# Load both models
models = {
    "V1 Naive Bayes": joblib.load(
        "scam_model.joblib"
    ),
    "V2 Hybrid Logistic Regression": joblib.load(
        "scam_model_v2.joblib"
    )
}

# Load challenge dataset
data = pd.read_csv("independent_test.csv")

X = data["text"]

y = data["label"].map({
    "ham": 0,
    "scam": 1
})

if y.isna().any():
    raise ValueError("Invalid labels found.")

threshold = 0.45

results = []

for name, model in models.items():

    print("\n" + "=" * 50)
    print(name)
    print("=" * 50)

    probabilities = model.predict_proba(X)[:, 1]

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

    matrix = confusion_matrix(
        y, predictions, labels=[0, 1]
    )

    tn, fp, fn, tp = matrix.ravel()

    print(f"Accuracy: {accuracy:.2%}")
    print(f"Precision: {precision:.2%}")
    print(f"Recall: {recall:.2%}")
    print(f"F1 Score: {f1:.2%}")

    print("\nConfusion Matrix:")
    print(matrix)

    print("\nCorrectly detected scams:", tp)
    print("Correctly detected genuine:", tn)
    print("Missed scams:", fn)
    print("False alarms:", fp)

    results.append({
        "Model": name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1": f1,
        "Missed Scams": fn,
        "False Alarms": fp
    })

    data[name + " Score"] = probabilities
    data[name + " Prediction"] = predictions

print("\n===== FINAL COMPARISON =====")

comparison = pd.DataFrame(results)

print(comparison.round(4).to_string(index=False))

data.to_csv(
    "model_predictions_comparison.csv",
    index=False
)

print("\nComparison saved successfully!")