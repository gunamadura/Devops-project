# Task 3 – Kubernetes Deployment

Deploys a Python Flask application on Kubernetes with auto-scaling and monitoring via Prometheus + Grafana.

## Architecture

```
                      ┌─────────┐
                      │ Ingress │ (python-app.local)
                      └────┬────┘
                           │
                      ┌────▼────┐
                      │ Service │ ClusterIP :80
                      └────┬────┘
                    ┌──────┴──────┐
               ┌────▼────┐  ┌────▼────┐
               │ Pod (1)  │  │ Pod (2)  │   ← HPA: 2–10 replicas
               └──────────┘  └──────────┘
                      │
               ┌──────▼──────┐
               │  Prometheus  │ → scrapes /metrics
               └──────┬──────┘
               ┌──────▼──────┐
               │   Grafana    │ → dashboards
               └──────────────┘
```

## Prerequisites

- Kubernetes cluster (Minikube, kind, or cloud)
- `kubectl` configured
- Docker (to build the app image)
- Metrics Server (for HPA) – on Minikube: `minikube addons enable metrics-server`

## Quick Start (Minikube)

```bash
# Start Minikube
minikube start

# Enable required addons
minikube addons enable metrics-server
minikube addons enable ingress

# Build the Docker image inside Minikube
eval $(minikube docker-env)
cd kubernetes/app
docker build -t python-app:latest .

# Deploy the application
kubectl apply -f kubernetes/manifests/

# Deploy monitoring
kubectl apply -f kubernetes/monitoring/

# Access the app
minikube service python-app --url

# Access Prometheus  (NodePort 30090)
minikube service prometheus --url

# Access Grafana     (NodePort 30030, login: admin / admin123)
minikube service grafana --url
```

## Add `/etc/hosts` Entry for Ingress

```bash
echo "$(minikube ip)  python-app.local" | sudo tee -a /etc/hosts
```

Then visit `http://python-app.local` in your browser.

## File Structure

```
kubernetes/
├── app/
│   ├── app.py              # Flask + Prometheus metrics
│   ├── requirements.txt
│   └── Dockerfile
├── manifests/
│   ├── deployment.yaml     # 2 replicas
│   ├── service.yaml        # ClusterIP
│   ├── ingress.yaml        # Nginx Ingress
│   └── hpa.yaml            # CPU-based autoscaler
├── monitoring/
│   ├── prometheus-config.yaml
│   ├── prometheus-deployment.yaml
│   ├── prometheus-service.yaml
│   ├── grafana-deployment.yaml
│   ├── grafana-service.yaml
│   ├── grafana-datasource.yaml
│   ├── grafana-dashboard-provider.yaml
│   └── grafana-dashboard.yaml
└── README.md
```

## Grafana Dashboard

Pre-provisioned dashboard includes:

| Panel                     | Type       |
|---------------------------|------------|
| Total HTTP Requests       | Timeseries |
| Request Latency (p95)     | Timeseries |
| HTTP Requests by Status   | Pie Chart  |
| Active Replicas           | Stat       |
| Request Rate by Method    | Bar Gauge  |
