"""Builds notebooks/colab_finetune.ipynb from scripts/train.py (split on '# %%')."""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
src = (root / "scripts" / "train.py").read_text()
cells = []
for chunk in re.split(r"^# %%", src, flags=re.M):
    chunk = chunk.strip("\n")
    if not chunk.strip():
        continue
    if chunk.startswith(" [markdown]"):
        body = "\n".join(l[2:] if l.startswith("# ") else l.lstrip("#") for l in chunk.split("\n")[1:])
        cells.append({"cell_type": "markdown", "metadata": {}, "source": body})
    else:
        lines = [re.sub(r"^# !", "!", l) if l.startswith("# !") else l for l in chunk.split("\n")]
        body = "\n".join(lines).strip("\n")
        cells.append({"cell_type": "code", "metadata": {}, "execution_count": None,
                      "outputs": [], "source": body})
for c in cells:
    c["source"] = c["source"].splitlines(keepends=True)
nb = {"cells": cells, "nbformat": 4, "nbformat_minor": 5,
      "metadata": {"accelerator": "GPU", "colab": {"provenance": []},
                   "kernelspec": {"name": "python3", "display_name": "Python 3"}}}
(root / "notebooks" / "colab_finetune.ipynb").write_text(json.dumps(nb, indent=1))
print("wrote notebook with", len(cells), "cells")
