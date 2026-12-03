FROM python:3.11-slim

RUN useradd -m -u 1000 user
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=7860 \
    HOME=/home/user \
    PATH="/home/user/.local/bin:${PATH}" \
    HF_HOME=/home/user/.cache/huggingface

COPY --chown=user:user requirements.txt ./
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY --chown=user:user . .

RUN mkdir -p /home/user/.cache/huggingface /app/artifacts /app/backend && \
    chown -R user:user /home/user /app

USER user

# Ensure serialized baseline fallback exists inside the container
RUN python -m ml.train

EXPOSE 7860

# Keep DISABLE_TRANSFORMER=0 on Hugging Face Spaces (16GB RAM free tier).
# Set DISABLE_TRANSFORMER=1 on low-memory (<1GB) hosts such as Render Free.
CMD ["sh", "-c", "uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-7860}"]
