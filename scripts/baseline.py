"""TF-IDF + logistic regression baseline. Run: python scripts/baseline.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.pipeline import make_pipeline

from src.data import load_banking77

ds = load_banking77()
train, test = ds["train"], ds["test"]
labels = train.features["label"].names
print(len(labels), "classes |", len(train), "train |", len(test), "test")

# class distribution plot for the README
counts = [0] * len(labels)
for y in train["label"]:
    counts[y] += 1
plt.figure(figsize=(12, 3.5))
plt.bar(range(len(labels)), counts)
plt.xlabel("Intent class"); plt.ylabel("Training examples"); plt.title("Banking77 class distribution")
plt.tight_layout(); plt.savefig("results/class_distribution.png", dpi=150)

model = make_pipeline(
    TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
    LogisticRegression(max_iter=2000, C=10),
)
model.fit(train["text"], train["label"])
pred = model.predict(test["text"])
metrics = {
    "model": "tfidf_logreg",
    "accuracy": round(accuracy_score(test["label"], pred), 4),
    "macro_f1": round(f1_score(test["label"], pred, average="macro"), 4),
}
print(metrics)
Path("results").mkdir(exist_ok=True)
Path("results/baseline_metrics.json").write_text(json.dumps(metrics, indent=2))
