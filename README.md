# Support Ticket Classifier + RAG Assistant

An end-to-end NLP system for customer support: it **classifies** an incoming ticket into one of 77 banking intents (fine-tuned DistilBERT), **retrieves** the most relevant help articles (sentence embeddings + FAISS), and **drafts a grounded reply** with an LLM that is instructed to answer only from the retrieved context. Low-confidence or unanswerable tickets are flagged for a human.

**Live demo:** _add your Hugging Face Space link_ | **Model:** _add your Hub link_

```
ticket ─► DistilBERT classifier ─► category + confidence ──┐
   │                                                       ├─► JSON response (FastAPI)
   └─► MiniLM embeddings ─► FAISS top-k ─► LLM (grounded) ─┘
```

## Results
_Fill these in from the files in `results/` after you run the scripts. Do not publish numbers you did not measure._

| Component | Metric | Value |
|-----------|--------|-------|
| TF-IDF + LogReg baseline | Accuracy / Macro-F1 | `results/baseline_metrics.json` |
| DistilBERT (fine-tuned) | Accuracy / Macro-F1 | `distilbert_metrics.json` |
| Retrieval (30 questions) | Hit@1 / Hit@3 | `results/rag_metrics.json` |
| Generation | Faithfulness (manual, n=30) | from `results/rag_answers.csv` |
| API | p50 / p95 latency | `scripts/latency_test.py` |

## Quickstart
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env                                  # add ANTHROPIC_API_KEY (optional)

python scripts/baseline.py                            # 1. baseline + class plot
# 2. Fine-tune on Colab GPU: open notebooks/colab_finetune.ipynb, run all, download final.zip
unzip final.zip -d models/                            #    -> models/final/
python scripts/error_analysis.py                      # 3. confusion pairs, weakest classes
python scripts/evaluate_rag.py --generate             # 4. retrieval metrics + answers to grade
uvicorn api.main:app --reload                         # 5. API at http://localhost:8000/docs
python app/demo.py                                    # 6. Gradio demo
python scripts/latency_test.py http://localhost:8000  # 7. p50/p95
pytest                                                # 8. tests
```
If `ANTHROPIC_API_KEY` is not set the app still works: it returns the top retrieved article instead of an LLM-written reply.

## API
`POST /analyze` `{"text": "My card hasn't arrived"}`
```json
{"category": "card_arrival", "confidence": 0.97, "needs_human": false,
 "sources": ["Card delivery times", "..."], "suggested_reply": "...", "latency_ms": 412}
```

## Project layout
```
api/main.py          FastAPI service          scripts/train.py        fine-tuning (also -> notebook)
src/classifier.py    DistilBERT inference     scripts/baseline.py     TF-IDF baseline
src/rag.py           FAISS retrieval          scripts/evaluate_rag.py hit@k + answers to grade
src/generate.py      grounded LLM reply       scripts/error_analysis.py confusion analysis
app/demo.py          Gradio UI                data/kb/                synthetic KB + eval questions
tests/               pytest                   DEPLOY.md               Hugging Face / Render guide
```

## Design decisions
- **DistilBERT over an LLM for classification:** cheaper, faster, deterministic, and easy to evaluate on 77 fixed classes.
- **Validation split:** hyperparameters/checkpoints chosen on a held-out 10% of train; the test set is evaluated once.
- **Grounding:** the prompt restricts the model to retrieved context, and a similarity threshold (`MIN_RETRIEVAL_SCORE`) routes weak matches to a human instead of guessing.
- **Confidence gating:** classifier confidence < 0.5 sets `needs_human`.

## Limitations
- The knowledge base is **synthetic** (30 short articles for a fictional bank), so retrieval scores are optimistic compared with a real, messy help center.
- Banking77 is single-turn and English-only; the classifier has no notion of "none of the above", so out-of-domain tickets rely on the confidence threshold.
- Faithfulness is graded manually on 30 answers, a small sample.
- Latency is dominated by the LLM call and CPU inference.

## Future work
Out-of-scope detection, a cross-encoder reranker, LLM-as-judge faithfulness checks, drift monitoring on live traffic, batched/ONNX inference.
