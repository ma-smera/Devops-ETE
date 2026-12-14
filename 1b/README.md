# 1b - Jobs, CronJobs, ConfigMap, Secret and Helm

The Cats vs Dogs app (image `cats-dogs:v3`) reads its settings from environment variables,
so configuration changes do not need a new image.

## Files
- `app/` - application (reads ConfigMap and Secret values from env vars)
- `k8s/job.yaml` - one-time Job that seeds initial votes
- `k8s/cronjob.yaml` - CronJob (every 2 minutes) that clears old vote data
- `k8s/configmap.yaml` - non-sensitive settings
- `k8s/secret.yaml` - sample database credential (base64)
- `k8s/deployment.yaml`, `k8s/service.yaml` - app using the ConfigMap and Secret
- `helm/cats-dogs/` - Helm chart for the app

## Steps
```powershell
docker build -t cats-dogs:v3 app
kind load docker-image cats-dogs:v3 --name cats-dogs

# ConfigMap, Secret and the app
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml

# Job
kubectl apply -f k8s/job.yaml
kubectl logs job/cats-dogs-seed-job

# CronJob
kubectl apply -f k8s/cronjob.yaml
kubectl get cronjobs
kubectl get jobs

# Helm install and upgrade
helm install catsdogs helm/cats-dogs -n helm-demo --create-namespace
kubectl port-forward svc/catsdogs-service 8086:80 -n helm-demo
helm upgrade catsdogs helm/cats-dogs -n helm-demo --set config.welcomeMessage="Configuration updated using helm upgrade!" --set config.themeColor="#e8f8f5"
helm history catsdogs -n helm-demo
```
