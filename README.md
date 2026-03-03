# DevOps Engineer Assignment

A comprehensive DevOps project covering Infrastructure as Code, CI/CD, Kubernetes orchestration, and cloud automation.

## Project Structure

```
Devops-project/
├── terraform/              # Task 1 – Infrastructure as Code
├── ci-cd-pipeline/         # Task 2 – CI/CD Pipeline
│   ├── app/                #   Node.js application + Dockerfile
│   └── k8s/                #   Kubernetes manifests
├── kubernetes/             # Task 3 – Kubernetes Deployment
│   ├── app/                #   Python Flask app + Dockerfile
│   ├── manifests/          #   K8s Deployment, Service, Ingress, HPA
│   └── monitoring/         #   Prometheus & Grafana
├── python-s3-upload/       # Task 4 – S3 Upload Script
└── .github/workflows/      # GitHub Actions CI/CD pipeline
```

---

## Task 1: Infrastructure as Code (Terraform)

Provisions an AWS EC2 instance running Nginx with a custom "Deployed via Terraform" webpage. Uses variables for multi-environment support (dev/prod).

**→ [terraform/README.md](terraform/README.md)**

```bash
cd terraform
terraform init
terraform plan -var-file="dev.tfvars"
terraform apply -var-file="dev.tfvars"
```

---

## Task 2: CI/CD Pipeline (GitHub Actions)

GitHub Actions workflow that builds, tests, and deploys a Node.js app as a Docker container to Kubernetes, with automatic rollback on failure.

**→ [ci-cd-pipeline/README.md](ci-cd-pipeline/README.md)**

```bash
# Local development
cd ci-cd-pipeline/app
npm install && npm test

# Docker
docker build -t nodejs-cicd-app .
docker run -p 3000:3000 nodejs-cicd-app
```

---

## Task 3: Kubernetes Deployment

Deploys a Python Flask app on Kubernetes with 2+ replicas, Ingress routing, CPU-based auto-scaling (HPA), and monitoring via Prometheus + Grafana.

**→ [kubernetes/README.md](kubernetes/README.md)**

```bash
# Minikube quick start
minikube start
minikube addons enable metrics-server
minikube addons enable ingress

cd kubernetes/app
eval $(minikube docker-env)
docker build -t python-app:latest .

kubectl apply -f kubernetes/manifests/
kubectl apply -f kubernetes/monitoring/
```

---

## Task 4: Python S3 Upload Script

CLI tool to upload files (including large ones > 100 MB) to S3 using multipart upload, with retry logic, logging, presigned URLs, config file support, and recursive folder upload.

**→ [python-s3-upload/README.md](python-s3-upload/README.md)**

```bash
cd python-s3-upload
pip install -r requirements.txt
python upload_to_s3.py --file backup.tar.gz --bucket my-bucket
```

---

## Prerequisites

| Tool       | Required For     | Install Link                                             |
|------------|------------------|----------------------------------------------------------|
| Terraform  | Task 1           | https://developer.hashicorp.com/terraform/downloads      |
| AWS CLI    | Tasks 1, 4       | https://aws.amazon.com/cli/                              |
| Docker     | Tasks 2, 3       | https://docs.docker.com/get-docker/                      |
| kubectl    | Tasks 2, 3       | https://kubernetes.io/docs/tasks/tools/                  |
| Minikube   | Tasks 2, 3       | https://minikube.sigs.k8s.io/docs/start/                 |
| Node.js 18 | Task 2           | https://nodejs.org/                                      |
| Python 3.10+ | Tasks 3, 4     | https://www.python.org/downloads/                        |
