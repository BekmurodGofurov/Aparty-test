# ── IAM Service Dockerfile ────────────────────────────────────────────────────
# Uses python:3.11-slim to keep the image small (~200 MB vs ~900 MB for full).
# The .venv directory is NOT copied — pip installs directly into the image's
# system Python, which is the correct pattern for Docker containers.

FROM python:3.11-slim

# Prevent Python from writing .pyc files and enable unbuffered stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# ── Layer cache optimization ──────────────────────────────────────────────────
# Copy requirements first so that this layer is only rebuilt when deps change.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Application source ────────────────────────────────────────────────────────
COPY app/ ./app/

# ── Hardening: run as an unprivileged user and report health to Docker ────────
RUN useradd --system --no-create-home --shell /usr/sbin/nologin app
USER app

HEALTHCHECK --interval=15s --timeout=5s --start-period=20s --retries=5 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)" || exit 1

# ── Runtime ───────────────────────────────────────────────────────────────────
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
