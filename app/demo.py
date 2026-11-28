"""Gradio demo: python app/demo.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import gradio as gr

from src import classifier, generate, rag

EXAMPLES = [
    "I still haven't received my new card, it's been 10 days",
    "Why was I charged a fee when I withdrew cash abroad?",
    "I don't recognise a payment on my account",
]


def run(text):
    if not text.strip():
        return "", "", "", ""
    cat, conf = classifier.classify(text)
    retrieved = rag.retrieve(text, k=3)
    reply = generate.generate_answer(text, retrieved)
    sources = "\n".join(f"- {d['title']} ({s:.2f})" for d, s in retrieved)
    flag = "Low confidence: route to a human" if conf < 0.5 else "Confident"
    return cat, f"{conf:.1%}  ({flag})", sources, reply


with gr.Blocks(title="Support Ticket Assistant") as demo:
    gr.Markdown("# Support Ticket Classifier + RAG Assistant")
    with gr.Row():
        with gr.Column():
            ticket = gr.Textbox(lines=3, label="Customer ticket",
                                placeholder="My card hasn't arrived yet...")
            with gr.Row():
                clear = gr.Button("Clear")
                submit = gr.Button("Submit", variant="primary")
            gr.Examples(EXAMPLES, inputs=ticket)
        with gr.Column():
            category = gr.Textbox(label="Predicted category")
            confidence = gr.Textbox(label="Confidence")
            sources = gr.Textbox(label="Retrieved articles")
            reply = gr.Textbox(label="Suggested reply (top matching article)", lines=4)

    outputs = [category, confidence, sources, reply]
    submit.click(run, ticket, outputs)
    ticket.submit(run, ticket, outputs)
    clear.click(lambda: ("", "", "", "", ""), None, [ticket] + outputs)

if __name__ == "__main__":
    demo.launch()