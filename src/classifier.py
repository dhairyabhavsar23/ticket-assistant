"""Intent classifier (fine-tuned DistilBERT). Model is loaded lazily and cached."""
import os
from functools import lru_cache

MODEL_DIR = os.getenv("MODEL_DIR", "models/final")  # local folder or Hugging Face Hub id


@lru_cache(maxsize=1)
def _load():
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(MODEL_DIR)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR).eval()
    return tok, model


def classify(text: str):
    """Return (category, confidence)."""
    import torch

    tok, model = _load()
    inputs = tok(text, return_tensors="pt", truncation=True, max_length=64)
    with torch.no_grad():
        probs = torch.softmax(model(**inputs).logits, dim=-1)[0]
    conf, idx = probs.max(dim=0)
    return model.config.id2label[idx.item()], float(conf)
