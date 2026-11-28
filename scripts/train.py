# %% [markdown]
# # Fine-tune DistilBERT on Banking77
# Run on a GPU (Colab: Runtime > Change runtime type > T4 GPU).
# Hyperparameters are tuned on a validation split; the test set is used ONCE at the end.

# %%
# !pip install -q "transformers>=4.46" datasets accelerate scikit-learn

# %%
import json
import numpy as np
from datasets import load_dataset
from sklearn.metrics import accuracy_score, f1_score
from transformers import (AutoModelForSequenceClassification, AutoTokenizer,
                          DataCollatorWithPadding, Trainer, TrainingArguments)

try:
    ds = load_dataset("PolyAI/banking77")
except Exception:
    ds = load_dataset("legacy-datasets/banking77")

labels = ds["train"].features["label"].names
id2label = {i: l for i, l in enumerate(labels)}
label2id = {l: i for i, l in id2label.items()}

# %%
# Hold out 10% of train as validation (stratified) so the test set stays untouched.
split = ds["train"].train_test_split(test_size=0.1, seed=42, stratify_by_column="label")
train_ds, val_ds, test_ds = split["train"], split["test"], ds["test"]

MODEL = "distilbert-base-uncased"
tok = AutoTokenizer.from_pretrained(MODEL)
tokenize = lambda b: tok(b["text"], truncation=True, max_length=64)
train_t, val_t, test_t = (d.map(tokenize, batched=True) for d in (train_ds, val_ds, test_ds))

# %%
model = AutoModelForSequenceClassification.from_pretrained(
    MODEL, num_labels=len(labels), id2label=id2label, label2id=label2id)


def compute_metrics(p):
    logits, y = p
    pred = np.argmax(logits, axis=-1)
    return {"accuracy": accuracy_score(y, pred), "macro_f1": f1_score(y, pred, average="macro")}


args = TrainingArguments(
    output_dir="checkpoints",
    eval_strategy="epoch",
    save_strategy="epoch",
    learning_rate=5e-5,
    per_device_train_batch_size=32,
    per_device_eval_batch_size=64,
    num_train_epochs=5,
    weight_decay=0.01,
    warmup_ratio=0.1,
    load_best_model_at_end=True,
    metric_for_best_model="macro_f1",
    save_total_limit=2,
    report_to="none",
    fp16=True,  # needs a GPU; set to False on CPU
)
trainer = Trainer(model=model, args=args, train_dataset=train_t, eval_dataset=val_t,
                  processing_class=tok, data_collator=DataCollatorWithPadding(tok),
                  compute_metrics=compute_metrics)
trainer.train()

# %%
# Final, one-time evaluation on the held-out TEST set.
res = trainer.evaluate(test_t, metric_key_prefix="test")
metrics = {"model": "distilbert-base-uncased", "accuracy": round(res["test_accuracy"], 4),
           "macro_f1": round(res["test_macro_f1"], 4)}
print(metrics)
json.dump(metrics, open("distilbert_metrics.json", "w"), indent=2)

trainer.save_model("final")
tok.save_pretrained("final")

# %%
# Download the model: zip it and grab the file (or push to the Hugging Face Hub below).
# !zip -r final.zip final distilbert_metrics.json
# from google.colab import files; files.download("final.zip")

# %%
# OPTIONAL: push to the Hub (recommended for deployment). Create a token at
# huggingface.co/settings/tokens (write access), then:
# from huggingface_hub import login; login()
# model.push_to_hub("YOUR_USERNAME/banking77-distilbert"); tok.push_to_hub("YOUR_USERNAME/banking77-distilbert")
