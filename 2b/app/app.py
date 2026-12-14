import os
import socket
import threading
import time

from flask import Flask, jsonify, redirect, render_template_string, request, url_for
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest

app = Flask(__name__)
APP_VERSION = os.getenv("APP_VERSION", "v4-metrics")

votes = {"cats": 0, "dogs": 0}

# ---- Prometheus metrics exposed on /metrics (the application exporter) ----
REQUESTS = Counter("catsdogs_http_requests_total", "HTTP requests handled",
                   ["method", "endpoint", "status"])
LATENCY = Histogram("catsdogs_http_request_duration_seconds", "HTTP request latency",
                    ["endpoint"])
VOTES = Counter("catsdogs_votes_total", "Votes cast", ["animal"])
STRESS_ACTIVE = Gauge("catsdogs_stress_active", "1 while a CPU stress test is running")

PAGE = """
<!DOCTYPE html>
<html>
<head><title>Cats vs Dogs</title>
<style>
 body { font-family: Arial, sans-serif; text-align: center; background: #fdf6e3; margin-top: 50px; }
 .btn { font-size: 24px; padding: 15px 40px; margin: 20px; border: none; border-radius: 8px; color: white; }
 .cats { background: #e67e22; } .dogs { background: #2980b9; }
</style></head>
<body>
  <h1>Cats vs Dogs</h1>
  <form method="post" action="/vote/cats" style="display:inline"><button class="btn cats">Cats ({{ votes.cats }})</button></form>
  <form method="post" action="/vote/dogs" style="display:inline"><button class="btn dogs">Dogs ({{ votes.dogs }})</button></form>
  <p>Version {{ version }} - served by pod {{ host }}</p>
  <p>Metrics for Prometheus: <a href="/metrics">/metrics</a></p>
</body>
</html>
"""


@app.before_request
def start_timer():
    request.start_time = time.time()


@app.after_request
def record_metrics(response):
    if request.path != "/metrics":
        endpoint = request.url_rule.rule if request.url_rule else "unknown"
        REQUESTS.labels(request.method, endpoint, response.status_code).inc()
        LATENCY.labels(endpoint).observe(time.time() - request.start_time)
    return response


@app.route("/")
def index():
    return render_template_string(PAGE, votes=votes, version=APP_VERSION, host=socket.gethostname())


@app.route("/vote/<animal>", methods=["POST"])
def vote(animal):
    if animal not in votes:
        return jsonify({"error": "unknown animal"}), 404
    votes[animal] += 1
    VOTES.labels(animal).inc()
    return redirect(url_for("index"))


@app.route("/health")
def health():
    return jsonify({"status": "ok", "version": APP_VERSION})


def burn_cpu(seconds):
    STRESS_ACTIVE.set(1)
    end = time.time() + seconds
    while time.time() < end:
        sum(i * i for i in range(10000))
    STRESS_ACTIVE.set(0)


@app.route("/stress")
def stress():
    """Simulates a resource problem: keeps one CPU core busy for N seconds."""
    seconds = int(request.args.get("seconds", 120))
    threading.Thread(target=burn_cpu, args=(seconds,), daemon=True).start()
    return jsonify({"stress": "started", "seconds": seconds, "pod": socket.gethostname()})


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)
