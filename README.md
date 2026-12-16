# MLOps Project 1 — Production-Grade Customer Churn Service

A machine learning service that predicts customer churn using FastAPI, MLflow experiment tracking, automated model evaluation, and a Docker-based deployment workflow.

## 1. Project Overview

This project develops and operates a production-oriented machine learning service for predicting whether a telecom customer is likely to cancel their subscription.

> **Project Background:** This project builds on the provided Lab 2 starter service for customer churn prediction. The starter includes a FastAPI service, automated tests, a multi-stage non-root Dockerfile, and a GitHub Actions workflow. If the starter was used, its use should be acknowledged in the project submission video.
>
> The datasets `data/churn_v1.csv` and `data/churn_v2.csv` are carried over from the Lab 1 starter kit.

The service provides:

- A REST API built with FastAPI.
- A trained churn prediction model.
- Model training and experiment tracking using MLflow.
- Evaluation and comparison of multiple candidate models.
- A promotion gate to control which model becomes the champion.
- Automated testing, security scanning, Docker image building, and publishing through GitHub Actions.
- Kubernetes deployment using Minikube.

## 2. System Components

| Component | Purpose |
|---|---|
| FastAPI | Exposes the prediction and health endpoints. |
| Scikit-learn | Trains and runs the machine learning models. |
| MLflow | Tracks experiments, parameters, metrics, and model artifacts. |
| Promotion Gate | Evaluates candidate models before promotion. |
| Docker | Packages the API and its model into a container image. |
| GitHub Actions | Automates testing, image building, security scanning, and publishing. |
| Trivy | Scans the container image for security vulnerabilities. |
| GHCR | Stores published container images. |
| Kubernetes | Manages the application deployment and replicas. |
| Minikube | Provides a local Kubernetes environment. |

## 3. Repository Structure

```text
mlops-project-1/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── train.yml
├── artifacts/
├── data/
├── k8s/
│   ├── deployment.yaml
│   └── service.yaml
├── models/
├── scripts/
│   ├── promote.py
│   └── smoke_test.sh
├── src/
│   ├── app/
│   │   └── main.py
│   └── train/
│       └── train_mlflow.py
├── tests/
├── docker-compose.mlflow.yml
├── docker-compose.deploy.yml
├── Dockerfile
├── MODEL_SELECTION.md
├── requirements.txt
├── requirements-dev.txt
├── sample_request.json
├── ARCHITECTURE.md
├── COST.md
├── RUNBOOK.md
└── README.md
```

## 4. Prerequisites

Make sure the following tools are installed:

- Python 3.12
- Git
- Docker Desktop or Docker Engine
- Docker Compose

For Kubernetes deployment:

- Minikube
- kubectl

## 5. Quick Start

### One-command start (Docker)

Build and start the API with one command:

```bash
docker compose -f docker-compose.deploy.yml up --build -d
```

Check `http://localhost:8000/health` and `http://localhost:8000/docs`. Stop it with:

```bash
docker compose -f docker-compose.deploy.yml down
```

### Install dependencies

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

Install the development dependencies:

```bash
pip install -r requirements-dev.txt
```

### Train the local model

```bash
python -m src.train.train
```

### Run the API

```bash
uvicorn src.app.main:app --host 0.0.0.0 --port 8000
```

The API is available at:

- API: `http://localhost:8000`
- Interactive API documentation: `http://localhost:8000/docs`
- Health endpoint: `http://localhost:8000/health`

## 6. API Endpoints

### Health Check

**GET `/health`**

Checks whether the API is running and returns model metadata.

Example:

```bash
curl http://localhost:8000/health
```

### Churn Prediction

**POST `/predict`**

Accepts customer information and returns a churn probability.

Example request:

```json
{
  "tenure_months": 5,
  "monthly_charges": 89.9,
  "contract": "month-to-month",
  "internet_service": "fiber",
  "support_calls": 3
}
```

Example response:

```json
{
  "churn_probability": 0.827,
  "model_version": "abc1234"
}
```

The returned probability is between 0 and 1.

## 7. MLflow Experiment Tracking

The project uses MLflow to track model training experiments.

Start the MLflow tracking server:

```bash
docker compose -f docker-compose.mlflow.yml up -d --wait
```

Open the MLflow interface:

`http://localhost:5000`

The tracking server uses a persistent Docker volume to store experiment data and artifacts.

Stop the server while keeping its data:

```bash
docker compose -f docker-compose.mlflow.yml down
```

To remove the server and its stored volume data:

```bash
docker compose -f docker-compose.mlflow.yml down -v
```

**Warning:** The `-v` option removes the associated volume and its stored data.

### Candidate Model Evaluation

The training workflow compares three candidate models:

- Logistic Regression
- Random Forest
- Gradient Boosting

The evaluation includes:

- AUC
- F1 score
- F1 score by contract slice
- P95 prediction latency
- Model size

See [MODEL_SELECTION.md](MODEL_SELECTION.md) for the recorded comparison and champion selection rationale.

## 8. Model Promotion

The promotion workflow uses a quality gate to decide whether a candidate model can replace the current champion.

The documented promotion criteria include:

- P95 prediction latency must not exceed 25 ms.
- A candidate replacing an existing champion must improve F1 by at least 0.005.

The training and promotion workflow is defined in:

`.github/workflows/train.yml`

The promotion logic is implemented in:

`scripts/promote.py`

A failed promotion gate prevents an unqualified candidate from being promoted.

## 9. Docker Deployment

Build the API image:

```bash
docker build -t mlops-churn-api:local .
```

Run the container:

```bash
docker run --rm -p 8000:8000 mlops-churn-api:local
```

Check the API:

```bash
curl http://localhost:8000/health
```

The local Docker Compose deployment configuration is available in `docker-compose.deploy.yml`.

## 10. Kubernetes Deployment

The project includes Kubernetes manifests for deploying the churn prediction API locally using Minikube.

The Kubernetes configuration includes:

- A Deployment with two application replicas.
- Startup, liveness, and readiness probes using `/health`.
- CPU and memory resource requests and limits.
- A NodePort Service exposing the API on port `30080`.

The manifests are located in:

- `k8s/deployment.yaml`
- `k8s/service.yaml`

For local Minikube deployment, build and load the `mlops-churn-api:local` image using the steps in RUNBOOK.md. CI publishes versioned images to GHCR as `ghcr.io/jode84/mlops-churn-api:<commit-sha>`.

The repository includes Minikube manifests and verification/rollback commands in RUNBOOK.md. Run those checks in your environment before describing a deployment as verified.

For complete deployment, verification, update, rollback, and troubleshooting instructions, see [RUNBOOK.md](RUNBOOK.md).

## 11. CI/CD Pipeline

The GitHub Actions workflow is defined in:

`.github/workflows/ci.yml`

The CI pipeline includes the following stages:

1. **Testing**
   - Install project dependencies.
   - Run Ruff code quality checks.
   - Train the local model.
   - Execute automated tests.

2. **Build and Smoke Test**
   - Build the Docker image.
   - Start the container.
   - Check the `/health` endpoint.
   - Send a prediction request to `/predict`.
   - Verify that the running model reports the expected commit SHA.

3. **Security Scan and Publishing**
   - Scan the image using Trivy.
   - Fail the workflow if fixable critical vulnerabilities are detected.
   - Publish the image to GitHub Container Registry (GHCR).

The image is tagged using the short Git commit SHA to support version identification and traceability.

The pull request workflow runs the testing stage. Image building, security scanning, and publishing are restricted to runs on the `main` branch.

The training and promotion workflow is maintained separately in `.github/workflows/train.yml`.

## 12. Testing

Run the code quality checks:

```bash
ruff check .
```

Run the automated tests:

```bash
pytest -q
```

The tests cover the API and related project functionality.

## 13. Additional Documentation

| Document | Description |
|---|---|
| [MODEL_SELECTION.md](MODEL_SELECTION.md) | Candidate model comparison and champion selection. |
| [RUNBOOK.md](RUNBOOK.md) | Operational deployment, rollback, and troubleshooting instructions. |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System architecture and component interactions. |
| [COST.md](COST.md) | Infrastructure cost estimates and assumptions. |

---

**Course:** AI381 – Machine Learning Operations
**Institution:** Jordan University of Science and Technology (JUST)
**Semester:** Fall 2026/2027
