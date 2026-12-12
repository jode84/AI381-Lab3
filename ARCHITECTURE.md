# System Architecture – AI381 Lab 3

## 1. Overview

This document describes the architecture of the AI381 Production-Grade ML Service.

The system predicts customer churn using a machine learning model exposed through a FastAPI REST API. It includes model training, experiment tracking, model evaluation, automated testing, containerization, and deployment workflows.

The architecture is organized into the following main areas:

- Data and model training.
- Experiment tracking and model promotion.
- Prediction API.
- CI/CD automation.
- Container deployment.

## 2. High-Level Architecture

The following diagram illustrates the main components and their interactions.

```mermaid
flowchart TD
    A["Customer Churn Datasets<br/>churn_v1.csv / churn_v2.csv"]
    B["Model Training<br/>Scikit-learn"]
    C["Candidate Models<br/>Logistic Regression<br/>Random Forest<br/>Gradient Boosting"]
    D["MLflow Tracking Server"]
    E["Model Evaluation<br/>AUC, F1, Latency, Size"]
    F["Promotion Gate"]
    G["Champion Model<br/>model.joblib"]
    H["FastAPI Service"]
    I["Prediction Request"]
    J["Prediction Response"]
    K["Docker Image"]

    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> F
    F --> G
    G --> H
    H --> K
    I --> H
    H --> J
```

## 3. Main Components

### 3.1 Data Layer

The project uses customer churn datasets:

- `data/churn_v1.csv`
- `data/churn_v2.csv`

These datasets are used during model training and evaluation.

### 3.2 Model Training

The training component is implemented using Scikit-learn.

The training workflow evaluates three candidate algorithms:

- Logistic Regression
- Random Forest
- Gradient Boosting

The models are evaluated using performance and operational metrics.

### 3.3 MLflow Experiment Tracking

MLflow is used to track model training experiments.

It stores:

- Model parameters.
- Evaluation metrics.
- Model artifacts.
- Dataset hash information.
- Model signatures and input examples.

The MLflow tracking server runs through Docker Compose and uses persistent storage.

### 3.4 Model Evaluation and Promotion

Candidate models are evaluated before promotion.

The project uses the following promotion criteria:

- P95 prediction latency must not exceed 25 ms.
- A candidate replacing an existing champion must improve its F1 score by at least 0.005.

The promotion script selects a qualified candidate and assigns the `champion` alias.

The selected model is exported as `artifacts/model.joblib`, with associated metadata.

### 3.5 Prediction API

The prediction service is implemented using FastAPI.

The main application is located at:

`src/app/main.py`

It exposes the following endpoints:

| Endpoint | Method | Purpose |
|---|---|---|
| `/health` | GET | Checks service health and returns model metadata. |
| `/predict` | POST | Returns a customer churn prediction. |
| `/metrics` | GET | Exposes application metrics. |

The API loads the trained model and its metadata to serve prediction requests.

### 3.6 Containerization

Docker packages the application and its required dependencies into a container image.

The Dockerfile uses a multi-stage build and runs the application as a non-root user.

Docker Compose configurations are provided for:

- MLflow tracking server.
- Local API deployment.

### 3.7 CI/CD Pipeline

GitHub Actions automates important development and delivery tasks.

The CI workflow includes:

1. Installing project dependencies.
2. Running Ruff code quality checks.
3. Training the local model.
4. Running automated tests.
5. Building the Docker image.
6. Running container smoke tests.
7. Scanning the image using Trivy.
8. Publishing the image to GitHub Container Registry (GHCR).

The image is tagged using the Git commit SHA to support traceability.

The model training and promotion workflow is maintained separately in `.github/workflows/train.yml`.

## 4. Deployment Architecture

The application supports local Docker-based execution.

The project also requires deployment to a local Kubernetes environment using Minikube.

The Minikube deployment architecture and Kubernetes manifests will be documented and updated after the deployment configuration is finalized by the deployment team member.

## 5. Model and Prediction Data Flow

The main model lifecycle follows these stages:

1. Customer churn datasets are provided to the training process.
2. Candidate models are trained using Scikit-learn.
3. Training runs and evaluation metrics are recorded in MLflow.
4. The promotion gate evaluates candidate models against the defined thresholds.
5. The selected champion model is exported with its metadata.
6. The FastAPI application loads the model.
7. A client sends customer information through the `/predict` endpoint.
8. The API returns a churn probability and model version.

## 6. Technology Stack

| Technology | Responsibility |
|---|---|
| Python | Main programming language |
| FastAPI | REST API |
| Scikit-learn | Machine learning |
| MLflow | Experiment tracking and model management |
| Docker | Application containerization |
| Docker Compose | Local service orchestration |
| GitHub Actions | CI/CD automation |
| Ruff | Code quality checks |
| Pytest | Automated testing |
| Trivy | Container vulnerability scanning |
| GHCR | Container image registry |
| Minikube | Local Kubernetes deployment target |

## 7. Architecture Notes

- The API and model are packaged together in a Docker image.
- MLflow tracking data is persisted using a Docker volume.
- Model promotion is controlled by evaluation thresholds.
- The CI workflow validates code and the container image before publishing.
- Git commit SHA tags help connect a published image to its source revision.
- Kubernetes deployment details are pending final integration with the deployment configuration.

---

**Course:** AI381 – Machine Learning Operations
**Institution:** Jordan University of Science and Technology (JUST)
**Semester:** Fall 2026/2027