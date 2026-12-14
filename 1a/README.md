# 1a - Cats vs Dogs on Kubernetes

A simple Flask "Cats vs Dogs" voting app deployed to a Kubernetes (kind) cluster.

## Files
- `app/` - application source and Dockerfile
- `k8s/deployment.yaml` - Deployment (2 replicas, CPU/memory requests and limits, RollingUpdate strategy)
- `k8s/service.yaml` - NodePort Service (port 80 -> container 5000, nodePort 30080)
- `kind-config.yaml` - kind cluster config (maps nodePort 30080 to localhost:8085)

## Steps
```powershell
# build images
docker build -t cats-dogs:v1 --build-arg APP_VERSION=v1 app
docker build -t cats-dogs:v2 --build-arg APP_VERSION=v2 app

# create cluster and load images
kind create cluster --name cats-dogs --config kind-config.yaml
kind load docker-image cats-dogs:v1 cats-dogs:v2 --name cats-dogs

# 1, 2, 3 - deployment (2 replicas, resources) and service
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl get deployments
kubectl get pods

# 4 - scale from 2 to 4 replicas
kubectl scale deployment cats-dogs-deployment --replicas=4

# 5 - rolling update to v2
kubectl set image deployment/cats-dogs-deployment cats-dogs=cats-dogs:v2
kubectl rollout status deployment/cats-dogs-deployment

# 6 - verify
kubectl rollout history deployment/cats-dogs-deployment
kubectl get deployments
kubectl get pods
curl http://localhost:8085/health
```
Open http://localhost:8085 in a browser to use the app.
