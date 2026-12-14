# 2b - Monitoring Cats vs Dogs with Prometheus, Alertmanager and Grafana

Everything runs on the local kind cluster `cats-dogs`.

| Part | Files | What it does |
|------|-------|--------------|
| Application exporter | `app/app.py` | Flask app with `prometheus_client`. `/metrics` exposes request count, latency, votes and a stress flag. `/stress?seconds=N` burns CPU to simulate a resource problem. |
| App deployment | `k8s/` | Namespace `cats-dogs-app`, 2 replicas with CPU/memory limits and `prometheus.io/*` scrape annotations, a Service, and a load generator for steady traffic. |
| Prometheus | `monitoring/prometheus/prometheus.yml` | Scrapes the app pods (Kubernetes service discovery), kube-state-metrics, cAdvisor (container CPU/memory via the kubelet) and Alertmanager. |
| Alert rules | `monitoring/prometheus/alert-rules.yml` | `CatsDogsAppDown` (0 pods available, critical), `CatsDogsReplicasMissing`, `CatsDogsHighCPU` (> 80% of CPU limit), `CatsDogsHighMemory` (> 80% of memory limit). |
| Alertmanager | `monitoring/alertmanager/alertmanager.yml` | Routes alerts to the `operations-team` receiver (webhook), sends resolved notices, inhibits the warning alert while the app is down. |
| Notification receiver | `monitoring/alert-receiver/` | Small webhook service that logs every notification and lists them on a web page. |
| kube-state-metrics | `monitoring/kube-state-metrics/` | Exporter for Kubernetes object state (available replicas, resource limits). |
| Grafana | `monitoring/grafana/` | Provisioned Prometheus data source and the "Cats vs Dogs - Application Monitoring" dashboard (10 panels). |

## Deploy

```powershell
docker build -t cats-dogs:v4-metrics 2b/app
kind load docker-image cats-dogs:v4-metrics --name cats-dogs
kubectl apply -f 2b/k8s/namespace.yaml
kubectl apply -f 2b/k8s/
kubectl apply -k 2b/monitoring
kubectl port-forward -n monitoring svc/prometheus 19090:9090
kubectl port-forward -n monitoring svc/alertmanager 19093:9093
kubectl port-forward -n monitoring svc/grafana 13000:3000
kubectl port-forward -n monitoring svc/alert-receiver 15001:5001
```

## Simulations

```powershell
# Resource problem: one pod runs at 100% of its CPU limit for 4 minutes
kubectl exec -n cats-dogs-app <pod> -- python -c "import urllib.request; print(urllib.request.urlopen('http://localhost:5000/stress?seconds=240').read().decode())"

# Application failure: no pods available
kubectl scale deployment cats-dogs -n cats-dogs-app --replicas=0
# Recovery
kubectl scale deployment cats-dogs -n cats-dogs-app --replicas=2
```

## Observed behaviour

* **CPU stress:** the stressed pod's CPU rose from about 0.02 cores to 0.25 cores, the full limit (99.9%). It was throttled at the limit. `CatsDogsHighCPU` went pending after about 45 seconds and fired 30 seconds later (the `for: 30s` window), about 75 seconds after the stress started. Alertmanager sent a FIRING notification to the operations team and, when the stress ended, a RESOLVED one. The other pod stayed normal. Total request rate fell (from about 15 to 9 req/s) and p95 latency spiked, because requests routed to the throttled pod were answered more slowly.
* **Outage:** after scaling to 0, available pods and scraped targets dropped to 0 and the request rate fell to 0. The load generator got "connection refused". `CatsDogsAppDown` (critical) fired after 30 seconds and the team was notified. `CatsDogsReplicasMissing` stayed inactive because scaling to 0 also sets the desired count to 0; it covers the case where pods crash while 2 are still desired (and is then inhibited by `CatsDogsAppDown`). After scaling back to 2, the pods were ready in a few seconds, traffic returned, and a RESOLVED notification was sent.
