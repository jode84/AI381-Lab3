# RUNBOOK — MLOps Churn API Operations

## 1. Purpose

This runbook explains how to start, verify, deploy, monitor, and roll back the MLOps Churn API. Commands are written for the repository root.

## 2. Prerequisites

- Python 3.12 and Git
- Docker Desktop or Docker Engine with Docker Compose
- For Kubernetes: Minikube and kubectl

Verify installations:

```bash
python --version
git --version
docker --version
docker compose version
kubectl version --client
minikube version
```

## 3. Clone and one-command startup

```bash
git clone https://github.com/jode84/mlops-project-1.git
cd mlops-project-1
docker compose -f docker-compose.deploy.yml up --build -d
```

Verify the service:

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d @sample_request.json
```

API documentation: http://localhost:8000/docs

Stop the local service:

```bash
docker compose -f docker-compose.deploy.yml down
```

## 4. Tests and code quality

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r requirements-dev.txt
ruff check .
pytest -q
```

## 5. MLflow operations

Start MLflow:

```bash
docker compose -f docker-compose.mlflow.yml up -d --wait
```

Open http://localhost:5000. Train and log candidates:

```bash
python -m src.train.train_mlflow
```

Run the promotion evaluation (set BATCH to the training batch when needed):

```bash
python scripts/promote.py --batch "$BATCH"
```

A candidate that does not improve F1 by the configured minimum remains unpromoted; the existing champion is preserved and the gate exits successfully. Missing training runs or candidates outside the latency budget remain real errors and return a non-zero status.

Stop MLflow while preserving its data:

```bash
docker compose -f docker-compose.mlflow.yml down
```

Do not add `-v` unless you intend to delete the persistent MLflow data volume.

## 6. Docker operations

Build and run manually if you are not using Compose:

```bash
docker build --build-arg GIT_SHA=local -t mlops-churn-api:local .
docker run --rm -p 8000:8000 --name mlops-churn-api mlops-churn-api:local
```

Inspect logs/status for a detached container:

```bash
docker ps
docker logs mlops-churn-api
```

## 7. Kubernetes / Minikube deployment

Start the local cluster:

```bash
minikube start --driver=docker
kubectl get nodes
```

Build the image directly into Minikube's Docker environment:

```bash
minikube image build -t mlops-churn-api:local .
```

Validate and apply the manifests:

```bash
kubectl apply --dry-run=client -f k8s/
kubectl apply -f k8s/
kubectl rollout status deployment/mlops-churn-api --timeout=180s
kubectl get deployments,pods,services
```

The Deployment requests two replicas and configures startup, liveness, and readiness probes against `/health`, plus CPU and memory requests/limits.

Access the API in one terminal:

```bash
kubectl port-forward service/mlops-churn-api 8080:8000
```

In another terminal, verify:

```bash
curl http://localhost:8080/health
curl -X POST http://localhost:8080/predict -H "Content-Type: application/json" -d @sample_request.json
```

## 8. Rollback procedures

### Kubernetes rollback

Check rollout history, then return to the previous ReplicaSet:

```bash
kubectl rollout history deployment/mlops-churn-api
kubectl rollout undo deployment/mlops-churn-api
kubectl rollout status deployment/mlops-churn-api --timeout=180s
kubectl get pods
```

Verify the rolled-back service using the port-forward and both API checks above. Keep the previous working image available in Minikube; otherwise Kubernetes cannot start the previous revision.

For a fully declarative rollback, restore the previous known-good `k8s/deployment.yaml` from Git and apply it:

```bash
git checkout <known-good-commit> -- k8s/deployment.yaml
kubectl apply -f k8s/deployment.yaml
kubectl rollout status deployment/mlops-churn-api --timeout=180s
```

After recovery, restore the intended branch version of the manifest before continuing development.

### Docker rollback

Run the previously built image tag:

```bash
docker compose -f docker-compose.deploy.yml down
docker run --rm -p 8000:8000 mlops-churn-api:<previous-tag>
```

Replace `<previous-tag>` with a real locally available image tag.

## 9. Troubleshooting

- **Port 8000 is busy:** inspect `docker ps`; stop only the project container or map another host port.
- **Docker daemon unavailable:** start Docker Desktop/Engine and retry.
- **Model artifacts missing:** train the baseline model with `python -m src.train.train`, then rebuild the image.
- **MLflow unavailable:** inspect `docker compose -f docker-compose.mlflow.yml logs`.
- **Pod not ready:** inspect `kubectl describe pod <pod-name>` and `kubectl logs <pod-name>`; confirm the image exists and `/health` responds.
- **Tests fail:** install `requirements-dev.txt`, review the first failing assertion, then rerun `pytest -q`.

## 10. Operational safety

- Run lint and tests before building a release image.
- Keep known-good image tags available before rolling out a new version.
- Verify health and prediction after deployment and rollback.
- Preserve MLflow's named volume during normal shutdown.
- Treat CI results as the source of truth; do not claim a deployment is verified until it has been run and checked.

---

**Course:** AI381 — Machine Learning Operations  
**Institution:** Jordan University of Science and Technology (JUST)  
**Project:** MLOps Project 1 / MLOps Churn API
