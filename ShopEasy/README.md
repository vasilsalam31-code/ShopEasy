# ShopEasy

A modern responsive shopping storefront with a four-service Docker architecture:

| Service | Technology | Purpose |
|---|---|---|
| Frontend | React + Nginx | Responsive shopping UI and reverse proxy |
| Backend | Python Flask + Gunicorn | Product API |
| Database | MySQL 8.4 | Persistent product catalogue |
| Cache | Redis 7.4 | Product response cache |

## Features

- Responsive storefront, search and category filters
- Product cards, saved-item interaction and client-side shopping bag
- Flask product API backed by MySQL
- Redis cache with a 60-second product cache
- Docker Compose health checks, custom bridge network and named volumes
- Multi-stage frontend and backend builds
- Non-root frontend and backend runtime containers
- Container health checks and `no-new-privileges`
- Trivy image scanning workflow
- Docker Hub image publishing workflow

> Demo scope: The shopping bag is currently browser-memory only. Authentication, real order persistence, payment processing, email, inventory administration and production checkout are not implemented. Do not accept real payments or customer data until those features are built and reviewed.

## Requirements

- Docker Desktop with Docker Compose v2
- Docker Hub account for publishing
- Trivy for vulnerability scanning

## 1. Configure environment

Copy `.env.example` to `.env` (PowerShell):

```powershell
Copy-Item .env.example .env
notepad .env
```

Set unique, strong passwords and set `DOCKERHUB_USERNAME` to your Docker Hub username. Keep `.env` private; never push it to a public repository.

## 2. Start all four services

Run from the project root:

```powershell
docker compose config
docker compose up -d --build
docker compose ps
```

Open the site at:

- Storefront: http://localhost:8080
- API health: http://localhost:8080/api/health
- Product API: http://localhost:8080/api/products

The frontend Nginx container forwards `/api/` requests to Flask. Flask reads products from MySQL and caches the response in Redis.

## 3. Useful commands

```powershell
docker compose logs -f
docker compose logs -f backend
docker compose exec backend python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:5000/api/health').read().decode())"
docker compose exec db mysql -u shopeasy -p shopeasy
docker compose exec redis redis-cli -a YOUR_REDIS_PASSWORD ping
docker compose restart
docker compose down
```

To remove containers and the persistent database/cache volumes (destructive):

```powershell
docker compose down -v
```

## 4. Architecture

```text
Browser
  |
  | http://localhost:8080
  v
Frontend: React static build + unprivileged Nginx
  |
  | /api/*
  v
Backend: Flask + Gunicorn
  |                 |
  v                 v
MySQL 8.4          Redis 7.4
(named volume)     (named volume)
```

All containers join the custom `shopeasy-net` bridge network. Only the frontend publishes a host port. MySQL and Redis are not exposed directly to the host.

## 5. Build and tag images

Update `.env` with your Docker Hub username, then:

```powershell
docker compose build
docker image ls
docker tag YOUR_USERNAME/shopeasy-frontend:latest YOUR_USERNAME/shopeasy-frontend:1.0.0
docker tag YOUR_USERNAME/shopeasy-backend:latest YOUR_USERNAME/shopeasy-backend:1.0.0
```

Replace `YOUR_USERNAME` with your actual Docker Hub username. Compose uses `DOCKERHUB_USERNAME` and `IMAGE_TAG` from `.env` when it builds the images.

## 6. Docker Hub publishing

Sign in:

```powershell
docker login
```

Push the `latest` tags:

```powershell
docker compose push frontend backend
```

For a release tag, change `IMAGE_TAG=1.0.0` in `.env`, then:

```powershell
docker compose build frontend backend
docker compose push frontend backend
```

Verify in Docker Hub repositories and locally:

```powershell
docker pull YOUR_USERNAME/shopeasy-frontend:1.0.0
docker pull YOUR_USERNAME/shopeasy-backend:1.0.0
docker image inspect YOUR_USERNAME/shopeasy-frontend:1.0.0
docker image inspect YOUR_USERNAME/shopeasy-backend:1.0.0
```

## 7. Trivy installation on Windows

Install with winget if available:

```powershell
winget install AquaSecurity.Trivy
trivy --version
```

If winget is unavailable, follow the official installation instructions:
https://trivy.dev/latest/getting-started/installation/

Scan every project-built application image:

```powershell
trivy image --severity HIGH,CRITICAL --ignore-unfixed YOUR_USERNAME/shopeasy-frontend:latest
trivy image --severity HIGH,CRITICAL --ignore-unfixed YOUR_USERNAME/shopeasy-backend:latest
```

Also scan the database and cache base images:

```powershell
trivy image --severity HIGH,CRITICAL --ignore-unfixed mysql:8.4
trivy image --severity HIGH,CRITICAL --ignore-unfixed redis:7.4-alpine
```

Create reports:

```powershell
New-Item -ItemType Directory -Force reports
trivy image --format table --output reports/frontend-trivy.txt YOUR_USERNAME/shopeasy-frontend:latest
trivy image --format table --output reports/backend-trivy.txt YOUR_USERNAME/shopeasy-backend:latest
trivy image --format table --output reports/mysql-trivy.txt mysql:8.4
trivy image --format table --output reports/redis-trivy.txt redis:7.4-alpine
```

Trivy results depend on the exact image digest and scan date. Record the scan date, image tag/digest, vulnerability ID, severity, fixed version (if available), action taken, and any accepted residual risk in `SECURITY-REPORT.md`. Do not claim vulnerabilities are fixed until a fresh scan confirms it.

## 8. Security checklist

- Replace all sample `.env` passwords before use.
- Never publish `.env`; it is excluded by `.dockerignore`.
- Keep database and Redis ports private.
- Use updated, pinned base image versions and rebuild regularly.
- Review Trivy findings; update affected packages/base images and rescan.
- Use HTTPS, secrets management, backups, rate limiting and least-privilege access before production.
- Configure a specific CORS origin if the API is ever exposed separately.
- Do not store payment-card data; use a compliant payment provider if payments are added.

## 9. Troubleshooting

**Port 8080 already in use:** change `WEB_PORT=8081` in `.env`, then run `docker compose up -d`.

**Backend waits for MySQL:** inspect `docker compose logs db backend`; verify `.env` values and wait for database health.

**Old database credentials persist:** changing `.env` does not rewrite an existing MySQL data volume. For a disposable development database only, `docker compose down -v` resets it and deletes stored data.

**Frontend shows preview products:** check `docker compose ps` and `docker compose logs backend`; test `/api/health`.

## 10. Assignment evidence

Capture screenshots of:
1. Website at `http://localhost:8080`
2. `docker compose ps` showing four healthy services
3. `docker compose logs backend`
4. Product API response
5. Trivy reports for all four images
6. Docker Hub repositories and published tags

Add the actual Trivy output and findings to `SECURITY-REPORT.md`.
