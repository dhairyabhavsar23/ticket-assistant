"""RAG evaluation.
  python scripts/evaluate_rag.py              -> retrieval hit@1 / hit@3
  python scripts/evaluate_rag.py --generate   -> also writes answers to results/rag_answers.csv
                                                 for MANUAL faithfulness grading
"""
import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import generate, rag

ap = argparse.ArgumentParser()
ap.add_argument("--generate", action="store_true")
args = ap.parse_args()

qs = json.loads((ROOT / "data/kb/eval_questions.json").read_text())
hit1 = hit3 = 0
rows = []
for q in qs:
    res = rag.retrieve(q["question"], k=3)
    ids = [d["id"] for d, _ in res]
    hit1 += ids[:1] == [q["article_id"]]
    hit3 += q["article_id"] in ids
    row = {"question": q["question"], "expected": q["article_id"], "retrieved": ids,
           "hit@3": q["article_id"] in ids}
    if args.generate:
        row["answer"] = generate.generate_answer(q["question"], res)
        row["faithful (y/n)"] = ""  # you fill this in by hand
    rows.append(row)

n = len(qs)
metrics = {"n_questions": n, "hit@1": round(hit1 / n, 3), "hit@3": round(hit3 / n, 3)}
print(metrics)
(ROOT / "results/rag_metrics.json").write_text(json.dumps(metrics, indent=2))
if args.generate:
    with open(ROOT / "results/rag_answers.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print("Wrote results/rag_answers.csv. Grade each answer y/n for faithfulness.")
