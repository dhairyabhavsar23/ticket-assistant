FROM python:3.11-slim
WORKDIR /app

# CPU-only torch keeps the image small
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY api ./api
COPY src ./src
COPY data ./data

# Model is pulled from the Hugging Face Hub at startup (set MODEL_DIR to your repo id),
# or mount a local folder: -v $(pwd)/models/final:/app/models/final
ENV MODEL_DIR=models/final
ENV HF_HOME=/tmp/hf
EXPOSE 7860
CMD uvicorn api.main:app --host 0.0.0.0 --port ${PORT:-7860}
