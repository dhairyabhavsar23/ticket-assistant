"""Dataset loading helpers."""


def load_banking77():
    from datasets import load_dataset

    try:
        return load_dataset("PolyAI/banking77")
    except Exception:  # newer `datasets` versions may need the parquet mirror
        return load_dataset("legacy-datasets/banking77")
