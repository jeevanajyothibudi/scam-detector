import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

# ==========================================
# 1. LOAD DATASETS
# ==========================================

sms = pd.read_csv(
    "sms.tsv",
    sep="\t",
    header=None,
    names=["label", "text"],
    encoding="utf-8"
)

mine = pd.read_csv(
    "my_messages.csv",
    encoding="utf-8"
)

data = pd.concat([sms, mine], ignore_index=True)

data = data.dropna(subset=["text", "label"])
data = data.drop_duplicates(subset="text")

data["y"] = data["label"].map({
    "ham": 0,
    "spam": 1,
    "scam": 1
})

if data["y"].isna().any():
    raise ValueError("Unexpected labels found in dataset.")

print("Total messages:", len(data))
print("Scam messages:", data["y"].sum())
print("Genuine messages:", (data["y"] == 0).sum())

# ==========================================
# 2. SPLIT DATASET
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    data["text"],
    data["y"],
    test_size=0.20,
    random_state=42,
    stratify=data["y"]
)

# ==========================================
# 3. WORD LEVEL TF-IDF
# ==========================================

def word_features():
    return TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        min_df=1,
        sublinear_tf=True
    )

# ==========================================
# 4. HYBRID TF-IDF
# ==========================================

def hybrid_features():
    return FeatureUnion([
        (
            "word",
            TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
                min_df=1,
                sublinear_tf=True
            )
        ),
        (
            "char",
            TfidfVectorizer(
                analyzer="char_wb",
                ngram_range=(3, 5),
                min_df=2,
                max_features=50000,
                sublinear_tf=True
            )
        )
    ])

# ==========================================
# 5. CREATE MODELS
# ==========================================

models = {
    "Word Naive Bayes": Pipeline([
        ("features", word_features()),
        ("classifier", MultinomialNB(alpha=0.1))
    ]),

    "Word Logistic Regression": Pipeline([
        ("features", word_features()),
        ("classifier", LogisticRegression(
            max_iter=1000,
            class_weight="balanced"
        ))
    ]),

    "Hybrid Naive Bayes": Pipeline([
        ("features", hybrid_features()),
        ("classifier", MultinomialNB(alpha=0.1))
    ]),

    "Hybrid Logistic Regression": Pipeline([
        ("features", hybrid_features()),
        ("classifier", LogisticRegression(
            max_iter=1000,
            class_weight="balanced"
        ))
    ])
}

# ==========================================
# 6. TRAIN AND COMPARE MODELS
# ==========================================

best_model = None
best_name = ""
best_f1 = -1

results = []

for name, model in models.items():

    print("\n" + "=" * 50)
    print(name)
    print("=" * 50)

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    precision = precision_score(
        y_test, predictions, zero_division=0
    )

    recall = recall_score(
        y_test, predictions, zero_division=0
    )

    f1 = f1_score(
        y_test, predictions, zero_division=0
    )

    print(f"Accuracy  : {accuracy:.2%}")
    print(f"Precision : {precision:.2%}")
    print(f"Recall    : {recall:.2%}")
    print(f"F1 Score  : {f1:.2%}")

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    results.append({
        "Model": name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1": f1
    })

    if f1 > best_f1:
        best_f1 = f1
        best_model = model
        best_name = name

# ==========================================
# 7. DISPLAY COMPARISON
# ==========================================

comparison = pd.DataFrame(results)

comparison = comparison.sort_values(
    by="F1",
    ascending=False
)

print("\n===== MODEL COMPARISON =====")

print(comparison.round(4).to_string(index=False))

comparison.to_csv(
    "model_comparison.csv",
    index=False
)

print("\n===== BEST MODEL =====")

print("Model:", best_name)
print(f"F1 Score: {best_f1:.2%}")

print("\nClassification Report:")

print(classification_report(
    y_test,
    best_model.predict(X_test),
    target_names=["Genuine", "Scam"],
    zero_division=0
))

# ==========================================
# 8. RETRAIN WINNER ON ALL TRAINING DATA
# ==========================================

best_model.fit(data["text"], data["y"])

# ==========================================
# 9. SAVE EXPERIMENTAL MODEL
# ==========================================

joblib.dump(
    best_model,
    "scam_model_v2.joblib"
)

print("\nModel saved as scam_model_v2.joblib")
print("Comparison saved as model_comparison.csv")