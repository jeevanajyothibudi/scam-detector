"""Train and evaluate a scam/spam text classifier."""
import os
import urllib.request
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.metrics import (classification_report, confusion_matrix,
                             precision_score, recall_score, f1_score)

SMS_URL = ("https://raw.githubusercontent.com/justmarkham/"
           "pycon-2016-tutorial/master/data/sms.tsv")

# 0. Download the public SMS dataset if we don't have it yet
if not os.path.exists("sms.tsv"):
    print("Downloading SMS dataset...")
    urllib.request.urlretrieve(SMS_URL, "sms.tsv")

# 1. Load data: 1 = scam/spam, 0 = safe
sms = pd.read_csv("sms.tsv", sep="\t", header=None,
                  names=["label", "text"], encoding="utf-8")
mine = pd.read_csv("my_messages.csv", encoding="utf-8")
data = pd.concat([sms, mine], ignore_index=True)
data["y"] = (data["label"].isin(["spam", "scam"])).astype(int)
data = data.drop_duplicates(subset="text").reset_index(drop=True)
print(f"Total messages: {len(data)} | scam/spam: {data['y'].sum()} "
      f"({data['y'].mean():.1%}) | safe: {(data['y'] == 0).sum()}")

# 2. Split BEFORE training; stratify keeps the same scam ratio in both parts
X_train, X_test, y_train, y_test = train_test_split(
    data["text"], data["y"], test_size=0.2, random_state=42, stratify=data["y"]
)

# 3. Two candidate models, same TF-IDF features
def make(clf):
    return Pipeline([
        ("tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2),
                                  sublinear_tf=True, min_df=1)),
        ("clf", clf),
    ])

models = {
    "Naive Bayes": make(MultinomialNB(alpha=0.1)),
    "Logistic Regression": make(LogisticRegression(
        max_iter=1000, class_weight="balanced")),
}

# 4. Evaluate on the held-out test set
best_name, best_f1, best_model = None, -1, None
for name, model in models.items():
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    p = precision_score(y_test, pred)
    r = recall_score(y_test, pred)
    f = f1_score(y_test, pred)
    print(f"\n=== {name} ===")
    print(f"precision={p:.3f} recall={r:.3f} f1={f:.3f}")
    print("confusion matrix [[TN FP] [FN TP]]:")
    print(confusion_matrix(y_test, pred))
    if f > best_f1:
        best_name, best_f1, best_model = name, f, model

print(f"\nBest model by F1: {best_name} ({best_f1:.3f})")
print(classification_report(y_test, best_model.predict(X_test),
                            target_names=["safe", "scam/spam"]))

# 5. Refit the winner on ALL data and save it
best_model.fit(data["text"], data["y"])
joblib.dump(best_model, "scam_model.joblib")
print("Saved scam_model.joblib")