"""Confusion analysis on the test set (CPU is fine). Needs models/final.
Run: python scripts/error_analysis.py"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import f1_score
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from src.classifier import MODEL_DIR
from src.data import load_banking77

test = load_banking77()["test"]
tok = AutoTokenizer.from_pretrained(MODEL_DIR)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR).eval()
names = model.config.id2label

preds = []
with torch.no_grad():
    for i in range(0, len(test), 64):
        batch = tok(test["text"][i:i + 64], return_tensors="pt", padding=True, truncation=True, max_length=64)
        preds += model(**batch).logits.argmax(-1).tolist()
y = np.array(test["label"]); p = np.array(preds)
print("accuracy:", (y == p).mean().round(4), "| macro F1:", round(f1_score(y, p, average="macro"), 4))

pairs = Counter((names[a], names[b]) for a, b in zip(y, p) if a != b)
df = pd.DataFrame([(a, b, n) for (a, b), n in pairs.most_common(15)], columns=["true", "predicted", "count"])
print("\nMost confused pairs:\n", df.to_string(index=False))
df.to_csv("results/top_confusions.csv", index=False)

per_class = pd.Series(f1_score(y, p, average=None), index=[names[i] for i in range(len(names))])
print("\nWeakest classes (F1):\n", per_class.nsmallest(8).round(3).to_string())
per_class.sort_values().to_csv("results/per_class_f1.csv")
