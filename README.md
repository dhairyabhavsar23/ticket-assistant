# Support Ticket Classifier + Semantic Search Assistant

An end-to-end NLP system for customer support. It **classifies** an incoming ticket into one of 77 banking intents (fine-tuned DistilBERT), **retrieves** the most relevant help articles (sentence embeddings + FAISS), and returns a suggested reply. Low-confidence tickets are flagged for a human. The reply defaults to the top retrieved article; an optional LLM step (Anthropic API) can draft a grounded answer from the retrieved context when an API key is set. The LLM path is implemented but was not evaluated in this project.

```
ticket ─► DistilBERT classifier ─► category + confidence ──┐
   │                                                       ├─► JSON response (FastAPI)
   └─► MiniLM embeddings ─► FAISS top-k ─► reply ──────────┘
                                  (optional: LLM grounded on retrieved context)
```

## Results

| Component | Metric | Value |
|-----------|--------|-------|
| TF-IDF + LogReg baseline | Accuracy / Macro-F1 | 89.06% / 0.8908 |
| DistilBERT (fine-tuned) | Accuracy / Macro-F1 | **91.95% / 0.9197** |
| Retrieval (30 questions, synthetic KB) | Hit@1 / Hit@3 | 86.7% / 100% |
| API latency (local CPU, 200 requests, no LLM call) | p50 / p95 | 74 ms / 88 ms |

Banking77 test set: 3,080 examples, 77 classes. The DistilBERT model was trained on 90% of the training set (10% held out for validation and checkpoint selection) and evaluated once on the test set. The baseline was trained on the full training set.

### Error analysis
The model's errors concentrate on semantically adjacent intents rather than unrelated ones. The most frequent confusion is `pending_transfer` predicted as `transfer_not_received_by_recipient` (8 of 40 test examples), followed by the `why_verify_identity` / `verify_my_identity` pair (12 errors combined). These intents often differ only in the customer's unstated goal, so short tickets are genuinely ambiguous. The weakest classes by F1 are `pending_transfer` (0.75) and `topping_up_by_card` (0.77). Possible improvements: merging near-duplicate intents, asking a clarifying question when the top two probabilities are close, or using a larger model.

## Quickstart
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env                                  # add ANTHROPIC_API_KEY (optional)

python scripts/baseline.py                            # 1. baseline + class plot
# 2. Fine-tune on Colab GPU: open notebooks/colab_finetune.ipynb, run all, download final.zip
unzip final.zip -d models/                            #    -> models/final/
python scripts/error_analysis.py                      # 3. confusion pairs, weakest classes
python scripts/evaluate_rag.py --generate             # 4. retrieval metrics + answers
python -m uvicorn api.main:app --reload               # 5. API at http://localhost:8000/docs
python app/demo.py                                    # 6. Gradio demo
python scripts/latency_test.py http://localhost:8000  # 7. p50/p95
python -m pytest                                      # 8. tests
```
Without `ANTHROPIC_API_KEY`, the app still works and returns the top retrieved article as the suggested reply.

## API
`POST /analyze` with `{"text": "My card hasn't arrived"}`
```json
{"category": "card_arrival", "confidence": 0.97, "needs_human": false,
 "sources": ["Card delivery times", "..."], "suggested_reply": "...", "latency_ms": 74}
```

## Project layout
```
api/main.py          FastAPI service          scripts/train.py        fine-tuning (also -> notebook)
src/classifier.py    DistilBERT inference     scripts/baseline.py     TF-IDF baseline
src/rag.py           FAISS retrieval          scripts/evaluate_rag.py hit@k + answers
src/generate.py      reply / optional LLM     scripts/error_analysis.py confusion analysis
app/demo.py          Gradio UI                data/kb/                synthetic KB + eval questions
tests/               pytest                   DEPLOY.md               Hugging Face / Render guide
```

## Design decisions
- **DistilBERT over an LLM for classification:** cheaper, faster, deterministic, and easy to evaluate on 77 fixed classes.
- **Validation split:** checkpoints chosen on a held-out 10% of train; the test set was evaluated once.
- **Similarity threshold:** weak retrieval matches (`MIN_RETRIEVAL_SCORE`) are routed to a human instead of guessing.
- **Confidence gating:** classifier confidence below 0.5 sets `needs_human`.

## Limitations
- The knowledge base is **synthetic** (30 short articles for a fictional bank), so retrieval scores are optimistic compared with a real, messy help center.
- Retrieval can mis-rank closely related articles. For example, a question about fees when withdrawing cash abroad ranked "Wrong exchange rate or extra currency charge" above "Cash withdrawal fees".
- Banking77 is single-turn and English-only; the classifier has no "none of the above" class, so out-of-domain tickets rely on the confidence threshold.
- Latency numbers were measured on a local CPU without an LLM call; deployed or LLM-backed latency will be higher.
- The optional LLM reply path is untested at evaluation level; no faithfulness metric is reported.

## Future work
Use the predicted category to boost matching articles, add a cross-encoder reranker, out-of-scope detection, LLM-as-judge faithfulness checks, drift monitoring on live traffic, and batched/ONNX inference.
