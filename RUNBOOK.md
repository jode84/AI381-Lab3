# RUNBOOK — Operations and Troubleshooting

## 1. Purpose

This runbook describes how to set up, run, monitor, and troubleshoot the Customer Churn Prediction ML service in a local development environment.

It covers:
- Python environment setup.
- Running the FastAPI service.
- Starting and accessing MLflow.
- Building and running the Docker image.
- Running automated tests and smoke tests.
- Common operational issues and recovery steps.

The Kubernetes/Minikube deployment instructions will be added after the final deployment manifests and configuration are integrated into the repository.

## 2. Prerequisites

Install the following tools before running the project:

- Python 3.12
- Git
- Docker Desktop or Docker Engine
- Docker Compose
- Bash-compatible terminal (Git Bash or WSL on Windows) for the smoke test script.

Verify the installations:

```bash
python --version
git --version
docker --version
docker compose version
```

## 3. Initial Setup

Clone the repository and navigate to the project directory:

```bash
git clone https://github.com/jode84/AI381-Lab3.git
cd AI381-Lab3
```

Create and activate a virtual environment.

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux/macOS:**

```bash
python -m venv .venv
source .venv/bin/activate
```

Install the project dependencies:

```bash
pip install -r requirements-dev.txt
```

## 4. Running the Application Locally

### 4.1 Train the Model

To train the local model:

```bash
python -m src.train.train
```

The training process generates the model artifacts required by the API.

### 4.2 Start the FastAPI Service

Run the API:

```bash
uvicorn src.app.main:app --host 0.0.0.0 --port 8000
```

The service will be available at:

- API: http://localhost:8000
- Interactive API documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/health
- Metrics: http://localhost:8000/metrics

### 4.3 Verify Service Health

Open:

```text
http://localhost:8000/health
```

The service should return a healthy status and model information.

### 4.4 Test a Prediction

Send a POST request to `/predict` using the following sample input:

```json
{
  "tenure_months": 5,
  "monthly_charges": 89.9,
  "contract": "month-to-month",
  "internet_service": "fiber",
  "support_calls": 3
}
```

The response should include a churn probability and model version.

## 5. MLflow Operations

### 5.1 Start the MLflow Server

Make sure Docker is running, then execute:

```bash
docker compose -f docker-compose.mlflow.yml up -d --wait
```

### 5.2 Access the MLflow UI

Open:

```text
http://localhost:5000
```

The MLflow interface can be used to inspect experiments, training runs, metrics, and model information.

### 5.3 Run MLflow Model Training

With the MLflow server running, execute:

```bash
python -m src.train.train_mlflow
```

The training process evaluates candidate models and logs their results to the `churn` experiment.

### 5.4 Stop MLflow

To stop the MLflow service:

```bash
docker compose -f docker-compose.mlflow.yml down
```

The command stops and removes the containers but preserves the named volume containing MLflow data.

**Important:** Avoid using `docker compose down -v` unless you intentionally want to delete the persistent MLflow volume and its stored data.

## 6. Docker Operations

### 6.1 Build the Docker Image

Build the application image:

```bash
docker build --build-arg GIT_SHA=local -t churn-api:local .
```

### 6.2 Run the Container

Start the container:

```bash
docker run -d --name churn-api-local -p 8000:8000 churn-api:local
```

Verify that it is running:

```bash
docker ps
```

Check the API health endpoint:

```text
http://localhost:8000/health
```

### 6.3 View Container Logs

```bash
docker logs churn-api-local
```

Follow logs continuously:

```bash
docker logs -f churn-api-local
```

### 6.4 Stop and Remove the Container

```bash
docker stop churn-api-local
docker rm churn-api-local
```

### 6.5 Docker Compose Deployment

The repository includes `docker-compose.deploy.yml` for running the API service.

After building the image with the expected image tag, start the service using:

```bash
docker compose -f docker-compose.deploy.yml up -d
```

Check its status:

```bash
docker compose -f docker-compose.deploy.yml ps
```

Stop the service:

```bash
docker compose -f docker-compose.deploy.yml down
```

## 7. Testing and Validation

### 7.1 Run Automated Tests

Run the test suite:

```bash
pytest -q
```

### 7.2 Run Code Quality Checks

```bash
ruff check .
```

### 7.3 Run the Smoke Test

The repository includes `scripts/smoke_test.sh`.

Run it from a Bash-compatible terminal after the API is available on the expected local port:

```bash
bash scripts/smoke_test.sh
```

The script checks that:
- The API becomes healthy.
- The `/health` endpoint returns a valid response.
- The `/predict` endpoint accepts the sample request.
- The churn probability is within the valid range.
- Model version information is returned.

## 8. Monitoring

Use the following endpoints and tools to monitor the service:

| Resource | Purpose |
|---|---|
| `/health` | Check API health and model information |
| `/metrics` | Inspect application metrics |
| `/docs` | Explore and test API endpoints |
| MLflow UI | Inspect experiments and model runs |
| `docker logs` | Review container logs |
| `docker ps` | Check running containers |

## 9. Troubleshooting

### 9.1 Port Already in Use

**Symptom:** The application cannot start because port 8000 or 5000 is already occupied.

**Resolution:**
- Check which containers are running:

```bash
docker ps
```

- Use another host port if necessary. For example:

```bash
docker run -d --name churn-api-local -p 8001:8000 churn-api:local
```

The API will then be available at `http://localhost:8001`.

Do not stop or remove unrelated containers.

### 9.2 Docker Is Not Running

**Symptom:** Docker commands fail to connect to the Docker daemon.

**Resolution:**
- Start Docker Desktop or the Docker Engine.
- Wait until Docker reports that it is running.
- Retry the command.

### 9.3 Model Artifact Is Missing

**Symptom:** The API cannot load its model.

**Resolution:**
- Verify that the expected model artifact exists.
- Run the local training command:

```bash
python -m src.train.train
```

- Restart the API after successful training.

### 9.4 MLflow Is Unavailable

**Symptom:** Training cannot connect to the MLflow tracking server.

**Resolution:**
- Verify that Docker is running.
- Check the MLflow container:

```bash
docker compose -f docker-compose.mlflow.yml ps
```

- Review its logs:

```bash
docker compose -f docker-compose.mlflow.yml logs
```

- Restart the service if needed:

```bash
docker compose -f docker-compose.mlflow.yml up -d --wait
```

### 9.5 Tests Fail

**Symptom:** Pytest reports failed tests.

**Resolution:**
- Review the failure output.
- Confirm that dependencies are installed:

```bash
pip install -r requirements-dev.txt
```

- Run the tests again:

```bash
pytest -q
```

### 9.6 Smoke Test Fails

**Symptom:** The smoke test cannot reach the API or receives an invalid response.

**Resolution:**
- Verify that the API container is running.
- Check the container logs.
- Confirm that the expected port is available.
- Verify that the sample request file exists.
- Retry the smoke test after the service becomes healthy.

## 10. Recovery and Rollback

### Local Docker Recovery

If a newly built image causes problems:

1. Stop the affected application container.
2. Remove the affected container.
3. Run the last known working image tag.
4. Verify the service using `/health` and `/predict`.

Example:

```bash
docker stop churn-api-local
docker rm churn-api-local
docker run -d --name churn-api-local -p 8000:8000 churn-api:previous
```

Replace `churn-api:previous` with the actual tag of the previously working image.

Do not remove persistent MLflow volumes during application recovery.

### Kubernetes / Minikube Recovery

**Pending deployment integration.**

The exact recovery and rollback commands will be documented after the final Kubernetes Deployment name, manifests, image tags, and deployment procedure are confirmed.

## 11. Deployment Notes

The project includes a Minikube deployment requirement. The final operational instructions must match the actual Kubernetes manifests and deployment process committed to the repository.

This section will be updated with:
- Minikube startup and status checks.
- Kubernetes deployment commands.
- Service access instructions.
- Pod and deployment health checks.
- Logs and troubleshooting.
- Rollback procedure.

## 12. Operational Best Practices

- Check `/health` after every deployment.
- Review container logs when the service behaves unexpectedly.
- Run automated tests before building a new image.
- Keep known-good image tags available for rollback.
- Preserve MLflow data when stopping services.
- Do not document a deployment as successful until it has been verified.

---

**Course:** AI381 – Machine Learning Operations
**Institution:** Jordan University of Science and Technology (JUST)
**Semester:** Fall 2026/2027