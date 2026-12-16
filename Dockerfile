# ---- Build stage: install dependencies and prepare the model ----
FROM python:3.12.15-slim-trixie AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt
ENV PYTHONPATH=/install/lib/python3.12/site-packages
COPY src/ src/
COPY data/ data/
COPY artifacts/ artifacts/
ARG GIT_SHA=local
# Package the promoted champion when available; otherwise train the baseline model.
RUN if [ -f artifacts/model.joblib ]; then \
      mkdir -p models && cp artifacts/model.joblib artifacts/metadata.json models/ && \
      python -c "import json,sys; p='models/metadata.json'; m=json.load(open(p)); m['model_version']=sys.argv[1][:7]; json.dump(m,open(p,'w'))" "$GIT_SHA"; \
    else \
      GIT_SHA=$GIT_SHA python -m src.train.train; \
    fi

# ---- Runtime stage: minimal image, non-root user ----
FROM python:3.12.15-slim-trixie
LABEL org.opencontainers.image.title="mlops-churn-api" \
      org.opencontainers.image.description="Customer churn prediction API for the MLOps project"
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MODEL_DIR=/app/models
RUN useradd --create-home --uid 10001 app
WORKDIR /app
COPY --from=builder /install /usr/local
COPY --from=builder /build/models models/
COPY src/ src/
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --start-period=10s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=2)"]
CMD ["uvicorn", "src.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
