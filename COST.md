# Cost Analysis – AI381 Production-Grade ML Service

## 1. Overview

This document estimates the infrastructure and operational costs of the AI381 Production-Grade ML Service.

The project is designed to run locally using Docker and Minikube. No paid cloud hosting service is assumed in the baseline deployment.

The estimates distinguish between direct software costs, local resource consumption, and potential costs associated with external services.

## 2. Deployment Assumptions

The cost analysis is based on the following assumptions:

- The application is deployed locally using Minikube.
- Docker is used to build and run application containers.
- MLflow runs locally using Docker Compose.
- GitHub Actions is used for CI automation.
- GitHub Container Registry (GHCR) is used to store container images.
- The development team uses existing computers and internet connections.
- No paid Azure, AWS, or other cloud infrastructure is included.
- No additional hardware is purchased specifically for this project.
- Kubernetes deployment uses two API replicas with defined CPU and memory requests and limits.

## 3. Cost Breakdown

| Component | Usage | Estimated Additional Cost |
|---|---|---:|
| Python | Application development and model training | $0 |
| FastAPI | API framework | $0 |
| Scikit-learn | Model training and prediction | $0 |
| MLflow | Experiment tracking and model management | $0 |
| Docker | Containerization | $0 under the assumed usage |
| Docker Compose | Local service orchestration | $0 |
| Minikube | Local Kubernetes environment | $0 |
| GitHub | Source code repository | $0 under an eligible free plan |
| GitHub Actions | CI workflow execution | Depends on available plan allowance |
| GHCR | Container image storage | Depends on applicable storage and bandwidth limits |
| Trivy | Container vulnerability scanning | $0 for the open-source scanner |

The listed zero-cost amounts refer to the assumed local or open-source usage. They do not include electricity, internet service, existing hardware costs, or any charges resulting from exceeded service allowances.

## 4. Local Infrastructure Costs

### 4.1 Compute Resources

The application, MLflow server, and Minikube environment run on existing development hardware.

No additional virtual machine or cloud compute instance is required in the baseline scenario.

The main resources consumed are:

- CPU processing during model training and container execution.
- RAM allocated to Docker and Minikube.
- Disk space for Docker images, datasets, MLflow artifacts, and logs.

These resources are provided by existing computers and are not treated as new infrastructure purchases.

### 4.2 Kubernetes Resource Allocation

The Kubernetes Deployment is configured to run two API replicas.

Each replica has the following resource allocation:

| Resource | Per Replica | Total (2 Replicas) |
|---|---:|---:|
| CPU Request | 100m | 200m |
| CPU Limit | 500m | 1000m (1 CPU) |
| Memory Request | 256 Mi | 512 Mi |
| Memory Limit | 512 Mi | 1024 Mi (1 Gi) |

The total resource requests represent the minimum resources Kubernetes schedules for the two API replicas.

The total limits represent the maximum CPU and memory allocation configured for these replicas.

These values describe configured resource allocation, not measured actual consumption. Actual usage depends on request traffic, model inference activity, and the available host resources.

### 4.3 Electricity

Electricity consumption is an operational cost of running the local environment.

It can be estimated using:

**Electricity Cost = Average Power (kW) × Operating Hours × Electricity Rate ($/kWh)**

The actual amount depends on the computer's power consumption, usage duration, and electricity tariff.

No fixed electricity amount is assumed because these values have not been measured.

### 4.4 Storage

Local storage is used for:

- Docker images and containers.
- MLflow experiment records and artifacts.
- Application model files.
- Training datasets.
- Logs and configuration files.

The project uses existing disk storage, so no separate storage purchase is included.

## 5. CI/CD and Container Registry Costs

GitHub Actions executes automated testing, code quality checks, Docker image building, security scanning, and image publishing.

The CI workflow runs the test stage and, on the main branch, builds the Docker image, performs security scanning, and publishes the image to GitHub Container Registry (GHCR).

The baseline cost is assumed to be zero if the repository remains within the applicable free usage allowance.

GHCR stores the published Docker images. Storage and data transfer may be subject to account-specific limits or charges.

The team should monitor GitHub usage and remove unnecessary old images when appropriate.

## 6. Estimated Baseline Cost

Under the local deployment assumptions:

| Cost Category | Baseline Estimate |
|---|---:|
| Application and open-source tools | $0 |
| Local compute infrastructure | $0 additional purchase |
| Local storage | $0 additional purchase |
| Cloud hosting | $0 |
| Electricity | Variable; not measured |
| GitHub Actions | Subject to free allowance |
| GHCR | Subject to applicable limits |

**Estimated additional infrastructure spending: $0**, provided that existing hardware is used and no paid service allowance is exceeded.

This is a baseline estimate, not a guarantee that every operational expense is zero.

## 7. Potential Future Costs

Additional costs may arise if the project is extended beyond the local academic deployment.

Examples include:

- Moving the API to a managed cloud hosting service.
- Using paid virtual machines or managed Kubernetes.
- Increasing container registry storage or bandwidth usage.
- Purchasing additional hardware.
- Using paid monitoring or logging services.

These costs are excluded because they are not part of the assumed baseline deployment.

## 8. Cost Optimization

The following practices help keep project costs low:

- Use Minikube for local Kubernetes deployment instead of paid cloud infrastructure.
- Prefer open-source tools where suitable.
- Reuse existing hardware.
- Avoid keeping unnecessary Docker images and containers.
- Monitor GitHub Actions usage.
- Keep MLflow artifacts and datasets organized.
- Stop local services when they are not needed.

## 9. Conclusion

The project can be developed, tested, and demonstrated using a local infrastructure setup without purchasing additional cloud resources.

The Kubernetes configuration defines the CPU and memory resources allocated to the two API replicas, while actual consumption depends on workload and runtime conditions.

The estimated additional infrastructure spending is zero under the stated assumptions. Electricity, existing hardware, internet access, and possible GitHub usage beyond free allowances remain separate operational considerations.

---

**Course:** AI381 – Machine Learning Operations
**Institution:** Jordan University of Science and Technology (JUST)
**Semester:** Fall 2026/2027