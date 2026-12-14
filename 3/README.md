# 3 - Node.js app with Git, GitHub Actions, Docker Hub and Docker Compose

Cats vs Dogs voting app written in Node.js (Express). Votes are stored in MongoDB.

| Item | Where |
|------|-------|
| Application | `src/` (Express app, MongoDB store), `public/style.css` |
| Build check / tests | `npm run build` (`scripts/build.js`), `npm test` (`test/`) |
| CI workflow | `.github/workflows/node-ci.yml`: runs on every push and pull request, installs dependencies, builds, tests and builds the Docker image |
| Dockerfile | `Dockerfile` (node:22-alpine, production dependencies only, non-root user, health check) |
| Docker Hub image | https://hub.docker.com/r/smeranil11/cats-dogs-node |
| Compose | `docker-compose.yml`: app + MongoDB on the `cats-dogs-net` network, votes kept in the `mongo-data` volume |

## Run

```powershell
docker compose up -d
docker compose ps
# open http://localhost:3000
```
