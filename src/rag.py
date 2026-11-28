"""Retrieval: embed the knowledge base and search it with FAISS."""
import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KB_PATH = ROOT / "data" / "kb" / "articles.json"
EMBED_MODEL = "all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def _load():
    import faiss
    import numpy as np
    from sentence_transformers import SentenceTransformer

    docs = json.loads(KB_PATH.read_text(encoding="utf-8"))
    embedder = SentenceTransformer(EMBED_MODEL)
    emb = embedder.encode(
        [d["title"] + ". " + d["text"] for d in docs], normalize_embeddings=True
    )
    index = faiss.IndexFlatIP(emb.shape[1])  # inner product == cosine (normalized)
    index.add(np.asarray(emb, dtype="float32"))
    return embedder, index, docs


def retrieve(query: str, k: int = 3):
    """Return a list of (article_dict, cosine_score)."""
    import numpy as np

    embedder, index, docs = _load()
    q = embedder.encode([query], normalize_embeddings=True)
    scores, ids = index.search(np.asarray(q, dtype="float32"), k)
    return [(docs[i], float(s)) for i, s in zip(ids[0], scores[0]) if i != -1]
