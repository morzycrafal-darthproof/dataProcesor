# BUDOWANIE PAKIETU
FROM python:3.10-slim AS builder

WORKDIR /build

COPY pyproject.toml README.md ./

COPY main.py loader.py validator.py analyzer.py exporter.py logger.py monitor.py ./

RUN python -m pip install --no-cache-dir build
RUN python -buuild --wheel

# URUCHAMIANIE APLIKACJI
FROM python:3.10-slim 

WORKDIR /app

ENV PYTHONUNBUFFERED = 1

COPY --from=builder /build/dist/*.whl /tmp/

RUN python -m pip install --no-cache-dir /tmp/*.whl \
    && rm /tmp/*.whl

COPY data/ ./data/

RUN useradd --create-home --user-group --uid 1000 appuser \
    && mkdir -p logs output \
    && chown -R appuser:appuser /app

USER appuser

CMD ["dataprocessor"]