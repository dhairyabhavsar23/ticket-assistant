"""Grounded answer generation.

Uses the Anthropic API if ANTHROPIC_API_KEY is set; otherwise falls back to
returning the top retrieved article so the app still works with no key.
"""
import os

MIN_SCORE = float(os.getenv("MIN_RETRIEVAL_SCORE", "0.25"))
LLM_MODEL = os.getenv("LLM_MODEL", "claude-haiku-5-5")
ESCALATE = "I'm not sure about this one, so I'm passing it to a human agent who will follow up."

SYSTEM = (
    "You are a customer support assistant for a bank. Answer using ONLY the "
    "provided context. If the context does not contain the answer, say you don't "
    "know and suggest escalating to a human agent. Be concise (max 4 sentences). "
    "Never invent fees, limits, or timeframes."
)


def build_prompt(ticket: str, retrieved) -> str:
    context = "\n\n".join(f"[{d['title']}]\n{d['text']}" for d, _ in retrieved)
    return f"Context:\n{context}\n\nCustomer ticket: {ticket}\n\nReply:"


def generate_answer(ticket: str, retrieved) -> str:
    if not retrieved or retrieved[0][1] < MIN_SCORE:
        return ESCALATE
    if not os.getenv("ANTHROPIC_API_KEY"):
        top = retrieved[0][0]
        return f"(No LLM key set. Top article: {top['title']}) {top['text']}"
    import anthropic

    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=LLM_MODEL,
        max_tokens=300,
        system=SYSTEM,
        messages=[{"role": "user", "content": build_prompt(ticket, retrieved)}],
    )
    return msg.content[0].text.strip()
