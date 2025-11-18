FROM python:3.12-slim AS base

WORKDIR /app

RUN apt-get update && apt-get install -y \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Crea non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copia il codice dell'applicazione
COPY --chown=appuser:appuser . .

USER appuser

# Comando di Default (puó essere sovrascritto in docker-compose)
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port 8000"]
