import pytest
from fastapi.testclient import TestClient

from api.main import app
from src import classifier, generate, rag
from src.generate import ESCALATE, generate_answer as real_generate_answer


@pytest.fixture(autouse=True)
def stub_models(monkeypatch):
    """Replace heavy model calls so tests run in milliseconds with no downloads."""
    monkeypatch.setattr(classifier, "classify", lambda text: ("card_arrival", 0.93))
    monkeypatch.setattr(rag, "retrieve", lambda q, k=3: [({"id": 1, "title": "Card delivery times", "text": "..."}, 0.8)])
    monkeypatch.setattr(generate, "generate_answer", lambda t, r: "Your card should arrive in 3-5 days.")


client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_analyze_returns_expected_fields():
    r = client.post("/analyze", json={"text": "Where is my card?"})
    assert r.status_code == 200
    body = r.json()
    assert body["category"] == "card_arrival"
    assert body["confidence"] == 0.93
    assert body["needs_human"] is False
    assert body["sources"] == ["Card delivery times"]
    assert "latency_ms" in body


def test_low_confidence_flags_human(monkeypatch):
    monkeypatch.setattr(classifier, "classify", lambda text: ("other", 0.2))
    assert client.post("/analyze", json={"text": "asdf"}).json()["needs_human"] is True


@pytest.mark.parametrize("payload", [{"text": ""}, {"text": "   "}, {}, {"text": "x" * 2001}])
def test_invalid_input_rejected(payload):
    assert client.post("/analyze", json=payload).status_code == 422


def test_generate_escalates_on_weak_retrieval():
    weak = [({"title": "t", "text": "x"}, 0.01)]
    assert real_generate_answer("hi", weak) == ESCALATE
    assert real_generate_answer("hi", []) == ESCALATE
