"""Send N requests to a running API and report p50/p95. Run: python scripts/latency_test.py [url] [n]"""
import json
import sys
import time
from pathlib import Path

import httpx
import numpy as np

url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
n = int(sys.argv[2]) if len(sys.argv) > 2 else 200
qs = [q["question"] for q in json.loads((Path(__file__).resolve().parents[1] / "data/kb/eval_questions.json").read_text())]

with httpx.Client(timeout=60) as c:
    for q in qs[:3]:  # warm-up
        c.post(f"{url}/analyze", json={"text": q})
    lat = []
    for i in range(n):
        t = time.perf_counter()
        r = c.post(f"{url}/analyze", json={"text": qs[i % len(qs)]})
        r.raise_for_status()
        lat.append((time.perf_counter() - t) * 1000)
print(f"n={n}  p50={np.percentile(lat, 50):.0f} ms  p95={np.percentile(lat, 95):.0f} ms  max={max(lat):.0f} ms")
print("Note: end-to-end latency includes the LLM call if ANTHROPIC_API_KEY is set.")
