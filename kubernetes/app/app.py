"""
Sample Python Flask application with Prometheus metrics.
Exposes / for the main page and /metrics for Prometheus scraping.
"""

from flask import Flask, jsonify
from prometheus_client import (
    Counter,
    Histogram,
    generate_latest,
    CONTENT_TYPE_LATEST,
)
import time
import os

app = Flask(__name__)

# ---- Prometheus Metrics -----
REQUEST_COUNT = Counter(
    "app_request_count", "Total HTTP requests", ["method", "endpoint", "status"]
)
REQUEST_LATENCY = Histogram(
    "app_request_latency_seconds", "Request latency in seconds", ["endpoint"]
)


@app.before_request
def start_timer():
    from flask import request as req

    req._start_time = time.time()


@app.after_request
def record_metrics(response):
    from flask import request as req

    latency = time.time() - getattr(req, "_start_time", time.time())
    REQUEST_COUNT.labels(req.method, req.path, response.status_code).inc()
    REQUEST_LATENCY.labels(req.path).observe(latency)
    return response


# ---- Application Routes -----
@app.route("/")
def index():
    return jsonify(
        {
            "message": "Hello from the Kubernetes Python App!",
            "version": os.getenv("APP_VERSION", "1.0.0"),
            "hostname": os.uname().nodename,
        }
    )


@app.route("/health")
def health():
    return jsonify({"status": "healthy"}), 200


@app.route("/ready")
def ready():
    return jsonify({"status": "ready"}), 200


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
