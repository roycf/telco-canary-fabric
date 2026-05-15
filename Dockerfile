FROM python:3.12-slim

WORKDIR /app

RUN useradd --create-home --uid 1000 appuser

COPY pyproject.toml README.md ./
COPY canary_fabric ./canary_fabric
COPY config ./config

RUN pip install --no-cache-dir .

USER appuser

EXPOSE 8080

ENV CANARY_FABRIC_HOST=0.0.0.0
ENV CANARY_FABRIC_PORT=8080

CMD ["uvicorn", "canary_fabric.api.app:app", "--host", "0.0.0.0", "--port", "8080"]
