# Hugging Face Docker Space for KhasiGPT
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    PORT=7860

# Install dependencies separately so source changes do not invalidate this layer.
COPY backend/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r /tmp/requirements.txt

# Hugging Face Spaces runs containers as UID 1000.
RUN useradd --create-home --uid 1000 user \
    && mkdir -p /home/user/app/data \
    && chown -R user:user /home/user

WORKDIR /home/user/app
COPY --chown=user:user . .

USER user

EXPOSE 7860

# Keep the existing FastAPI app and serve its bundled web/ frontend.
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "7860"]
