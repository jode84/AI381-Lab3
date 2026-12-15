"""Customer churn prediction API.

Run locally with:
    uvicorn src.app.main:app --host 0.0.0.0 --port 8000
"""
import json
import os
import time
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import BaseModel, Field

from src import schema

MODEL_DIR = Path(os.getenv("MODEL_DIR", "models"))
MODEL_PATH = MODEL_DIR / "model.joblib"
METADATA_PATH = MODEL_DIR / "metadata.json"

# Fail fast with a useful message if the image/local model artifacts are incomplete.
if not MODEL_PATH.is_file() or not METADATA_PATH.is_file():
    raise RuntimeError(
        f"Model artifacts are missing. Expected {MODEL_PATH} and {METADATA_PATH}. "
        "Run 'python -m src.train.train' or set MODEL_DIR to a directory containing both files."
    )

model = joblib.load(MODEL_PATH)
meta = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
if not isinstance(meta, dict) or "model_version" not in meta:
    raise RuntimeError(f"Invalid model metadata in {METADATA_PATH}: 'model_version' is required.")
if not hasattr(model, "predict_proba"):
    raise RuntimeError(f"Loaded model at {MODEL_PATH} does not implement predict_proba().")

app = FastAPI(title="Customer Churn Prediction API", version=str(meta["model_version"]))

REQUESTS = Counter("http_requests_total", "HTTP requests", ["path", "status"])
LATENCY = Histogram(
    "http_request_duration_seconds",
    "Request latency",
    ["path"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5),
)
PREDICTIONS = Histogram(
    "churn_prediction_probability",
    "Predicted churn probability",
    buckets=(0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0),
)


class Customer(BaseModel):
    tenure_months: int = Field(ge=0, le=120)
    monthly_charges: float = Field(gt=0, le=1000)
    contract: Literal["month-to-month", "one-year", "two-year"]
    internet_service: Literal["dsl", "fiber", "none"]
    support_calls: int = Field(ge=0, le=50)


@app.middleware("http")
async def observe(request: Request, call_next):
    start = time.perf_counter()
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    finally:
        path = request.url.path
        if path != "/metrics":
            LATENCY.labels(path).observe(time.perf_counter() - start)
            REQUESTS.labels(path, str(status_code)).inc()


@app.get("/health")
def health():
    """Return service health and the loaded model's lineage metadata."""
    return {"status": "ok", **meta}


@app.post("/predict")
def predict(customer: Customer):
    """Return the predicted probability that the customer will churn."""
    features = pd.DataFrame([customer.model_dump()])[schema.FEATURES]
    probability = float(model.predict_proba(features)[0, 1])
    if not 0.0 <= probability <= 1.0:
        raise RuntimeError("The model returned a probability outside [0, 1].")
    PREDICTIONS.observe(probability)
    return {
        "churn_probability": round(probability, 3),
        "model_version": meta["model_version"],
    }


@app.get("/metrics")
def metrics():
    """Expose Prometheus metrics."""
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
