# Task 2 – CI/CD Pipeline

A GitHub Actions pipeline that builds, tests, and deploys a Node.js application as a Docker container to Kubernetes, with automatic rollback on failure.

## Pipeline Stages

```
Checkout → Install → Test → Docker Build/Push → K8s Deploy → (Rollback on failure)
```

## Prerequisites

- GitHub repository with Actions enabled
- Docker Hub account
- Kubernetes cluster (Minikube, kind, or cloud) with a valid kubeconfig

## GitHub Secrets Required

| Secret            | Description                         |
|-------------------|-------------------------------------|
| `DOCKER_USERNAME` | Docker Hub username                 |
| `DOCKER_PASSWORD` | Docker Hub password or access token |
| `KUBE_CONFIG`     | Base64-encoded kubeconfig           |

### Generating `KUBE_CONFIG`

```bash
cat ~/.kube/config | base64 -w 0
```

## Local Development

```bash
cd ci-cd-pipeline/app

# Install dependencies
npm install

# Run the app
npm start          # → http://localhost:3000

# Run tests
npm test
```

## Docker (local)

```bash
cd ci-cd-pipeline/app

docker build -t nodejs-cicd-app .
docker run -p 3000:3000 nodejs-cicd-app
```

## Kubernetes (local – Minikube)

```bash
minikube start

# Deploy
kubectl apply -f ci-cd-pipeline/k8s/deployment.yaml
kubectl apply -f ci-cd-pipeline/k8s/service.yaml

# Access
minikube service nodejs-cicd-app
```

## File Structure

```
ci-cd-pipeline/
├── app/
│   ├── app.js          # Express application
│   ├── test.js         # Test suite
│   ├── package.json
│   └── Dockerfile
├── k8s/
│   ├── deployment.yaml # Kubernetes Deployment
│   └── service.yaml    # Kubernetes Service
└── README.md

.github/workflows/
└── ci-cd.yml           # GitHub Actions pipeline
```
