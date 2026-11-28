import time

from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator

from src import classifier, generate, rag

app = FastAPI(title="Support Ticket Assistant", version="1.0.0")
LOW_CONFIDENCE = 0.5


class Ticket(BaseModel):
    text: str = Field(..., max_length=2000)

    @field_validator("text")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Ticket text must not be empty.")
        return v.strip()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze")
def analyze(ticket: Ticket):
    start = time.perf_counter()
    category, conf = classifier.classify(ticket.text)
    retrieved = rag.retrieve(ticket.text, k=3)
    reply = generate.generate_answer(ticket.text, retrieved)
    return {
        "category": category,
        "confidence": round(conf, 3),
        "needs_human": conf < LOW_CONFIDENCE,
        "sources": [d["title"] for d, _ in retrieved],
        "suggested_reply": reply,
        "latency_ms": round((time.perf_counter() - start) * 1000),
    }
