"""Model tests: it loads, it is good enough, and it gives the same answer every time."""

import json

import joblib
import pandas as pd

from src import schema
from src.train import train


def test_model_loads_and_meets_quality_gate(model_dir):
    model = joblib.load(model_dir / "model.joblib")
    meta = json.loads((model_dir / "metadata.json").read_text())
    assert hasattr(model, "predict_proba")
    assert meta["auc"] >= train.MIN_AUC


def test_prediction_is_deterministic(model_dir, customer):
    """Repeated predictions and reloading the saved model must preserve the result."""
    model_path = model_dir / "model.joblib"
    model = joblib.load(model_path)
    X = pd.DataFrame([customer])[schema.FEATURES]

    first_prediction = float(model.predict_proba(X)[0, 1])
    repeated_prediction = float(model.predict_proba(X)[0, 1])
    reloaded_model = joblib.load(model_path)
    reloaded_prediction = float(reloaded_model.predict_proba(X)[0, 1])

    assert 0.0 <= first_prediction <= 1.0
    assert repeated_prediction == first_prediction
    assert reloaded_prediction == first_prediction
