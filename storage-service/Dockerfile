# ---------- etapa 1: exporta dependencias de produccion con Poetry ----------
FROM python:3.12-slim AS builder
ENV POETRY_VERSION=2.1.1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
RUN pip install "poetry==$POETRY_VERSION" poetry-plugin-export
WORKDIR /build
COPY pyproject.toml poetry.lock* ./
RUN poetry export --without dev --without-hashes -f requirements.txt -o requirements.txt

# ---------- etapa 2: imagen de ejecucion ----------
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PYTHONPATH=/app/src
WORKDIR /app
COPY --from=builder /build/requirements.txt .
RUN pip install -r requirements.txt
COPY src ./src
COPY migrations ./migrations
COPY alembic.ini ./alembic.ini

EXPOSE 8003
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8003/health').read()" || exit 1
CMD ["sh", "-c", "alembic upgrade head && uvicorn storage.main:app --host 0.0.0.0 --port 8003"]
