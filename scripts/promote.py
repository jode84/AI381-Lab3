"""MLOps model-promotion gate.

A candidate is promoted only when it meets the latency budget and improves F1
by at least MIN_GAIN. A candidate that does not improve is a normal outcome:
the champion stays unchanged and the workflow exits successfully.
""" 

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import mlflow
from mlflow import MlflowClient

REGISTERED_NAME = "mlops-churn-model"
ARTIFACTS = Path("artifacts")
CHAMPION_FILE = ARTIFACTS / "champion.json"
LATENCY_BUDGET_MS = 25.0
MIN_GAIN = 0.005


def best_candidate(batch: str) -> dict:
    runs = mlflow.search_runs(
        experiment_names=["churn"], filter_string=f"tags.batch = '{batch}'", output_format="list"
    )
    if not runs:
        sys.exit(f"No runs found for batch '{batch}'. Did train_mlflow.py run against the same MLflow server?")
    fast = [r for r in runs if r.data.metrics.get("p95_latency_ms", 1e9) <= LATENCY_BUDGET_MS]
    if not fast:
        sys.exit(f"BLOCKED: no candidate is within the {LATENCY_BUDGET_MS} ms latency budget.")
    run = max(fast, key=lambda r: r.data.metrics["f1"])
    return {
        "run_id": run.info.run_id,
        "model": run.data.params["model"],
        "f1": run.data.metrics["f1"],
        "auc": run.data.metrics["auc"],
        "p95_latency_ms": run.data.metrics["p95_latency_ms"],
        "data_sha256": run.data.params["data_sha256"],
        "model_uri": run.data.tags["model_uri"],
    }


def current_champion(path: Path) -> dict | None:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def should_promote(candidate: dict, champion: dict | None) -> bool:
    """Return whether the candidate qualifies; no champion means first promotion."""
    return champion is None or candidate["f1"] >= champion["f1"] + MIN_GAIN


def promote(candidate: dict) -> None:
    client = MlflowClient()
    version = mlflow.register_model(candidate["model_uri"], REGISTERED_NAME)
    client.set_registered_model_alias(REGISTERED_NAME, "champion", version.version)

    model = mlflow.sklearn.load_model(f"models:/{REGISTERED_NAME}@champion")
    ARTIFACTS.mkdir(exist_ok=True)
    joblib.dump(model, ARTIFACTS / "model.joblib")
    meta = {
        "model_version": os.getenv("GIT_SHA", "local")[:7],
        "mlflow_run_id": candidate["run_id"],
        "mlflow_model_version": int(version.version),
        "model": candidate["model"],
        "data_sha256": candidate["data_sha256"],
        "auc": round(candidate["auc"], 3),
        "f1": round(candidate["f1"], 3),
        "p95_latency_ms": round(candidate["p95_latency_ms"], 2),
        "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    (ARTIFACTS / "metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    CHAMPION_FILE.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"PROMOTED: {candidate['model']} is the new champion (MLflow version {version.version}).")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", default=os.getenv("BATCH", os.getenv("GIT_SHA", "local")[:7]))
    ap.add_argument("--champion-file", type=Path, default=CHAMPION_FILE, help="the champion to beat")
    a = ap.parse_args()

    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000"))
    candidate, champion = best_candidate(a.batch), current_champion(a.champion_file)
    print(f"Best candidate: {candidate['model']} | F1={candidate['f1']:.3f} | p95={candidate['p95_latency_ms']:.1f} ms")

    if champion is None:
        print("No champion exists; promoting the first candidate inside the latency budget.")
        promote(candidate)
        return 0

    print(f"Current champion: {champion['model']} | F1={champion['f1']:.3f}")
    if should_promote(candidate, champion):
        promote(candidate)
        return 0

    print(
        f"NOT PROMOTED: candidate F1 ({candidate['f1']:.3f}) does not improve "
        f"on champion F1 ({champion['f1']:.3f}) by at least {MIN_GAIN:.3f}. "
        "The current champion is unchanged. This is a normal outcome; CI will continue."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
