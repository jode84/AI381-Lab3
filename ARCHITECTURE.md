# System Architecture - AI381 Production-Grade ML Service

## 1. Overview

This project implements a production-oriented machine learning service that predicts customer churn using a FastAPI application and a Scikit-learn model.

The system combines model training, experiment tracking, model evaluation and promotion, automated testing, containerization, CI/CD, and Kubernetes deployment using Minikube.

The architecture is organized into the following areas:

- Data processing and model training.
- MLflow experiment tracking and model promotion.
- FastAPI prediction service.
- Docker containerization.
- GitHub Actions CI/CD.
- Kubernetes deployment using Minikube.
- Project documentation and operational procedures.

## 2. High-Level Architecture

The following diagram illustrates the main components and their interactions.

```mermaid
flowchart TD
    A["Customer Churn Datasets<br/>churn_v1.csv / churn_v2.csv"]
    B["Model Training<br/>Scikit-learn"]
    C["Candidate Models<br/>Logistic Regression, Random Forest,<br/>Gradient Boosting"]
    D["MLflow Tracking"]
    E["Model Evaluation<br/>AUC, F1, Latency, Size"]
    F["Promotion Gate"]
    G["Champion Model<br/>model.joblib"]
    H["FastAPI Application"]
    I["Prediction Request"]
    J["Prediction Response"]

    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
    I --> H
    H --> J

    K["GitHub Repository"] --> L["GitHub Actions CI"]
    L --> M["Tests and Lint"]
    M --> N["Docker Build and Smoke Test"]
    N --> O["Trivy Security Scan"]
    O --> P["Publish Image to GHCR"]

    Q["Pinned GHCR Image<br/>ghcr.io/jode84/mlops-project-1:aff1a1c"] --> R["Minikube"]
    R --> S["Kubernetes Deployment"]
    S --> T["API Pods<br/>2 Replicas"]
    U["Kubernetes Service<br/>NodePort 30080"] --> T
    V["Client Request"] --> U
    T -. contains .-> H
    T --> W["Health Probes<br/>/health"]
```

The model training workflow and CI/CD workflow are maintained separately. The CI pipeline publishes validated images to GHCR. The Kubernetes manifest remains pinned to the GHCR image tag recorded as Minikube-tested; newer CI image tags are not deployed automatically.

## 3. Main Components

| Component | Responsibility |
|---|---|
| Customer Churn Datasets | Provide the data used for model training and evaluation. |
| Scikit-learn | Provides the machine learning pipeline and candidate models. |
| MLflow | Tracks experiments, parameters, metrics, and model artifacts. |
| Model Promotion Gate | Evaluates candidate models and controls champion promotion. |
| FastAPI | Exposes the prediction and monitoring endpoints. |
| Docker | Packages the application and its dependencies into a container image. |
| Docker Compose | Supports local API and MLflow service execution. |
| GitHub Actions | Automates testing, image building, smoke testing, security scanning, and publishing. |
| Trivy | Scans container images for security vulnerabilities. |
| GHCR | Stores published Docker images. |
| Kubernetes | Manages API deployment, replicas, health checks, and service exposure. |
| Minikube | Provides the local Kubernetes environment. |

## 4. Model Training and Promotion Flow

The project uses the following datasets:

- `data/churn_v1.csv`
- `data/churn_v2.csv`

The training pipeline evaluates three candidate algorithms:

- Logistic Regression
- Random Forest
- Gradient Boosting

MLflow is used to track:

- Model parameters.
- Evaluation metrics.
- Model artifacts.
- Dataset hash information.
- Model signatures and input examples.
- Dataset information.
- Training runs.

The candidate models are evaluated using performance and operational metrics, including:

- AUC.
- F1 score.
- F1 score by contract slice.
- P95 prediction latency.
- Model size.

The model promotion gate uses the following criteria:

- P95 prediction latency must not exceed 25 ms.
- A candidate replacing an existing champion must improve its F1 score by at least 0.005.

The promotion script selects a qualified candidate and assigns the champion alias.

The selected model is exported as:

`artifacts/model.joblib`

The training and promotion workflow is maintained in:

`.github/workflows/train.yml`

The promotion logic is implemented in:

`scripts/promote.py`

MLflow tracking is configured through Docker Compose with persistent storage.

## 5. API Serving Flow

The prediction service is implemented using FastAPI.

The main application is located at:

`src/app/main.py`

The API exposes the following endpoints:

| Endpoint | Method | Purpose |
|---|---|---|
| `/health` | GET | Checks application health and returns model metadata. |
| `/predict` | POST | Returns a customer churn prediction. |
| `/metrics` | GET | Exposes application monitoring metrics. |

The `/metrics` endpoint exposes Prometheus metrics, including request counts, latency, errors, and predictions.

The application loads the available trained model and its metadata to serve prediction requests.

The API is packaged into a Docker image and can run locally or inside Kubernetes.

## 6. Containerization

Docker packages the application and its required dependencies into a container image.

The Dockerfile uses a multi-stage build and runs the application as a non-root user.

The project provides Docker Compose configurations for:

- MLflow tracking server.
- Local API deployment.

The container image is used for local execution and Kubernetes deployment.

## 7. CI/CD Workflow

The CI pipeline is defined in:

`.github/workflows/ci.yml`

The pipeline consists of the following stages:

### 7.1 Testing

- Install project dependencies.
- Run Ruff code quality checks.
- Train the local model.
- Execute automated tests.

### 7.2 Build and Smoke Test

- Build the Docker image.
- Start the container.
- Check the `/health` endpoint.
- Send a sample request to `/predict`.
- Verify the model version.

### 7.3 Security Scan

- Scan the Docker image using Trivy.
- Fail the workflow if fixable critical vulnerabilities are detected.

### 7.4 Image Publishing

- Publish the successfully validated image to GitHub Container Registry (GHCR).
- Tag the image using the short Git commit SHA.

The test job runs for pull requests. The build, scan, and publish job runs for pushes to the `main` branch and manual executions on `main`.

The model training and promotion workflow is maintained separately in `.github/workflows/train.yml`.

## 8. Kubernetes and Minikube Architecture

The application is deployed locally using Minikube and Kubernetes manifests stored in the repository.

The Kubernetes configuration consists of:

- `k8s/deployment.yaml`
- `k8s/service.yaml`

### 8.1 Deployment

The Deployment configuration has the following settings:

| Setting | Value |
|---|---|
| Deployment name | `churn-api` |
| Replicas | 2 |
| Container image | `ghcr.io/jode84/mlops-project-1:aff1a1c` |
| Image pull policy | `IfNotPresent` |
| Container port | 8000 |
| Model directory | `/app/models` |

### 8.2 Resource Configuration

Each API replica has the following resource requests and limits:

| Resource | Request | Limit |
|---|---:|---:|
| CPU | 100m | 500m |
| Memory | 256Mi | 512Mi |

### 8.3 Health Probes

Kubernetes uses the `/health` endpoint to monitor the application.

Three probes are configured:

- **Startup Probe:** Checks whether the application has started successfully.
- **Liveness Probe:** Checks whether the application is still running correctly.
- **Readiness Probe:** Checks whether the application is ready to receive traffic.

### 8.4 Service

The Kubernetes Service exposes the API using NodePort.

| Setting | Value |
|---|---|
| Service name | `churn-api` |
| Service type | NodePort |
| Service port | 8000 |
| Target port | 8000 |
| NodePort | 30080 |

The Service routes incoming requests to the available API Pods selected by the `app: churn-api` label.

## 9. Deployment and Request Flow

The local Minikube deployment follows these steps:

1. Build the application Docker image.
2. Make the image available inside the Minikube environment.
3. Apply the Kubernetes Deployment and Service manifests.
4. Kubernetes maintains two API replicas.
5. Health probes monitor application availability and readiness.
6. The Service exposes the API through NodePort.
7. Client requests are routed through the Service to the available API Pods.
8. FastAPI processes prediction requests using the loaded model.

The CI workflow separately publishes validated container images to GHCR.

The current Kubernetes Deployment references the pinned GHCR image `ghcr.io/jode84/mlops-project-1:aff1a1c` with the `IfNotPresent` image pull policy. The RUNBOOK documents pulling and loading this tested image into Minikube before deployment. Publishing a newer image to GHCR does not automatically update the Kubernetes Deployment; a new tag must be verified on Minikube before changing the manifest.

## 10. Repository Documentation

The project documentation is maintained alongside the source code.

| File | Purpose |
|---|---|
| `README.md` | Project overview, setup, and usage instructions. |
| `ARCHITECTURE.md` | System components and architecture. |
| `RUNBOOK.md` | Deployment, rollback, and troubleshooting procedures. |
| `COST.md` | Resource assumptions and cost estimates. |
| `MODEL_SELECTION.md` | Candidate model comparison and champion selection. |

## 11. Deployment Scope and Assumptions

The Kubernetes deployment uses Minikube as a local environment.

The current Kubernetes manifests define the API Deployment and NodePort Service.

The CI workflow publishes commit-tagged container images to GHCR, while the Kubernetes Deployment remains pinned to `ghcr.io/jode84/mlops-project-1:aff1a1c`, the image recorded as Minikube-tested in the RUNBOOK.

The RUNBOOK records a successful Minikube rollback test and provides the detailed recovery commands.

---

**Course:** AI381 - Machine Learning Operations

**Institution:** Jordan University of Science and Technology (JUST)

**Semester:** Fall 2026/2027
