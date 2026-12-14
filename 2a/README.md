# 2a - CI/CD pipeline with GitHub Actions

Pipeline file: [`.github/workflows/ci-cd.yml`](../.github/workflows/ci-cd.yml)

| Stage | Runs on | What it does |
|---|---|---|
| Trigger | - | Every push to `main` that changes `2a/**` or the workflow |
| Build | GitHub-hosted (ubuntu) | Installs dependencies, compiles the app, builds the Docker image `ghcr.io/ma-smera/cats-dogs:v1.<run number>` |
| Test | GitHub-hosted (ubuntu) | Runs pytest unit tests and a smoke test of the running container (`/health`, home page) |
| Publish image | GitHub-hosted (ubuntu) | Pushes the image to GitHub Container Registry with the version tag and `latest` |
| Deploy to Kubernetes | Self-hosted runner (Windows PC with kind) | Pulls the image, loads it into the kind cluster, applies the manifests, waits for the rollout |
| Verify | Self-hosted runner | Checks the pods and calls `http://localhost:8085/health` until it reports the new version |

## Files
- `app/` - Flask app, Dockerfile and `tests/` (pytest)
- `k8s/` - namespace, deployment (image set by the pipeline) and NodePort service (30080 -> localhost:8085)
