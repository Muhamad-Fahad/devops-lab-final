# CSC418 — DevOps for Cloud Computing (Terminal Examination Fall 2026)

| Field | Details |
|---|---|
| **Student Name** | Muhammad Fahad Saeed |
| **Registration No.** | `SP23-BSE-115` |
| **Course** | DevOps for Cloud Computing (`CSC418`) |
| **Instructor** | Dr. M. Hasanain Ch |
| **Exam Date** | 21 December 2026 |
| **Viva Date** | 23 December 2026 |
| **Project** | Apex Sports Club — Member & Activity Portal (3-Tier Cloud-Native App) |

---

## 1. Architecture Overview

The mid-term **Apex Sports Club** project has been upgraded to a decoupled **3-tier containerized architecture**:

```text
Browser  -->  Frontend (Nginx Alpine :8080 / K8s NodePort :30080)
                    │
                    ├── /           -> Static HTML, CSS, JS
                    ├── /api/*      -> Reverse Proxy -> Backend (Flask REST API :5000)
                    └── /health     -> Reverse Proxy -> Backend Health Check
                                                              │
                                                              ▼
                                                  Database (MongoDB 7.0 :27017)
                                                  Persistent Volume: mongo_data / mongo-pvc
```

| Tier | Folder | Technology | Port | Dockerfile |
|---|---|---|---|---|
| **Frontend** | `frontend/` | HTML / CSS / JS + Nginx Alpine | `80` (host `8080`, K8s `30080`) | `frontend/Dockerfile` |
| **Backend / API** | `backend/` | Python 3.11 + Flask + PyMongo + CORS | `5000` | `backend/Dockerfile` |
| **Database** | `database/` | MongoDB 7.0 + `init-mongo.js` seed | `27017` | `database/Dockerfile` |

---

## 2. Section A — Containerization (10 Marks)

### Task A1: Separate Dockerfiles
- [`frontend/Dockerfile`](frontend/Dockerfile) — Uses `nginx:1.27-alpine` with `envsubst` template [`frontend/nginx.conf.template`](frontend/nginx.conf.template) so `BACKEND_HOST` switches seamlessly between `backend` (Docker Compose) and `backend-service` (Kubernetes).
- [`backend/Dockerfile`](backend/Dockerfile) — Uses `python:3.11-slim`, installs `flask`, `pymongo`, `flask-cors`, `pytest`, exposes port `5000`, and includes a `/health` container `HEALTHCHECK`.
- [`database/Dockerfile`](database/Dockerfile) — Uses `mongo:7.0` and bakes in [`database/init-mongo.js`](database/init-mongo.js) to automatically seed `devops_db.players` on first startup.

### Task A2: Multi-Service Docker Compose
[`docker-compose.yml`](docker-compose.yml) defines:
- All 3 services: `database`, `backend`, `frontend`
- Shared bridge network: `sports_network`
- Persistent named volume: `mongo_data` mounted to `/data/db`
- Healthcheck-gated startup (`backend` waits for `database` to be healthy)

**Command run:**
```bash
docker compose up --build -d
docker ps
```

> **[INSERT SCREENSHOT 1: `docker ps` and/or Docker Desktop showing `sports_frontend`, `sports_backend`, `sports_database` all Running]**

---

## 3. Section B — CI/CD Automation (10 Marks)

Implemented with **GitHub Actions** in [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml).

### Task B1: Pipeline Stages
1. **Build (`build`)** — Sets up Python 3.11, installs backend deps, runs `py_compile`, verifies frontend artifacts, Dockerfiles, Compose file, and Kubernetes manifests.
2. **Automated Tests (`test`)** — Executes `pytest backend/tests/test_api.py -v` covering `/health`, standby mode, validation errors, and CRUD create/delete operations.
3. **Docker Build & Push (`docker-build-push`)** — Builds all 3 Docker images with Buildx and pushes to Docker Hub (`${{ secrets.DOCKERHUB_USERNAME }}/apex-sports-{frontend,backend,database}:latest` and `:<sha>`) on `push`.
4. **Deploy to Kubernetes (`deploy`)** — Injects the Docker Hub username, validates manifests with `kubectl apply --dry-run=client`, and deploys to the cluster when `KUBE_CONFIG` secret is configured.

### Task B2: Triggers
Configured to run automatically on every **`push`** and **`pull_request`** to `main` / `master`.

> **[INSERT SCREENSHOT 2: GitHub Actions workflow run showing all 4 stages passed (green checkmarks)]**

---

## 4. Section C — Kubernetes on Docker (10 Marks)

Kubernetes manifests are located in [`k8s/`](k8s/):
- [`k8s/namespace.yaml`](k8s/namespace.yaml) — Creates `apex-sports` namespace.
- [`k8s/database.yaml`](k8s/database.yaml) — `PersistentVolumeClaim` (`mongo-pvc`, 1Gi), `Deployment` (`database`), and `ClusterIP` `Service` (`database-service:27017`).
- [`k8s/backend.yaml`](k8s/backend.yaml) — `ConfigMap` (`backend-config`), `Deployment` (`backend` with readiness/liveness probes on `/health`), and `ClusterIP` `Service` (`backend-service:5000`).
- [`k8s/frontend.yaml`](k8s/frontend.yaml) — `ConfigMap` (`frontend-config` setting `BACKEND_HOST=backend-service`), `Deployment` (`frontend`), and **`LoadBalancer` `Service`** (`frontend-service`, `EXTERNAL-IP: 172.20.0.5`) exposed at **`http://localhost:8088`**.

**Commands run:**
```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/database.yaml
kubectl apply -f k8s/backend.yaml
kubectl apply -f k8s/frontend.yaml
kubectl get pods -n apex-sports
kubectl get svc -n apex-sports
```

> **[INSERT SCREENSHOT 3: `kubectl get pods -n apex-sports` showing all 3 pods in `Running` state]**
>
> **[INSERT SCREENSHOT 4: `kubectl get svc -n apex-sports` showing `database-service`, `backend-service`, and `frontend-service` (`LoadBalancer`, `8088:30080/TCP`)]**
>
> **[INSERT SCREENSHOT 5: Browser showing Apex Sports Club running at `http://localhost:8088` with database Online and player records loaded]**

---

## 5. Section D — Selenium Automated Testing (5 Marks)

Automated test script: [`tests/selenium_tests.py`](tests/selenium_tests.py)

### Task E1: Test Cases (4 Total — Minimum 3 Required)
1. **Homepage Load & UI Verification** — Confirms `#pageTitle`, `#sportsForm`, and `#playersList` load properly.
2. **Frontend-to-Backend API & DB Health** — Waits for `/health` response, asserts `Host:` badge is populated and `Database Status: Online`.
3. **Form Submission & MongoDB Persistence** — Submits a new player registration, verifies `#submissionSuccessMsg` confirmation banner appears, and confirms the new player renders in `#playersList`.
4. **Search Filter & Refresh Button Behavior** — Filters players by unique email (expects exact match count `1`), clears search, clicks `.btn-refresh`, and confirms full directory reloads.

**Command run:**
```bash
python tests/selenium_tests.py http://localhost:8088
```

> **[INSERT SCREENSHOT 6: Terminal output showing `RESULT: 4/4 TEST CASES PASSED` and/or `Screenshots/selenium_test_run.png`]**

---

## 6. Section E — Submission Checklist

- [x] Separate Dockerfiles (`frontend/`, `backend/`, `database/`)
- [x] `docker-compose.yml` with shared network + persistent volume
- [x] GitHub Actions CI/CD workflow (`.github/workflows/ci-cd.yml`)
- [x] Kubernetes manifests (`k8s/`)
- [x] Selenium automated test script (`tests/selenium_tests.py`)
- [ ] All 6 screenshots captured and embedded into Word/PDF report
- [ ] Export report as PDF or `.docx`
- [ ] Zip entire submission folder as **`SP23-BSE-115.zip`**

---

## 7. Quick Viva Prep (23 December 2026)
- **Why 3 separate Dockerfiles?** Separation of concerns — each tier can be built, scaled, updated, and patched independently.
- **How does Docker Compose persist MongoDB data?** Named volume `mongo_data` mounted to `/data/db` survives container restarts and recreations.
- **How does Nginx connect frontend to backend in both Compose and K8s?** `frontend/nginx.conf.template` uses `${BACKEND_HOST}` substituted via `envsubst` (`backend` in Compose, `backend-service` in Kubernetes).
- **What triggers the CI/CD pipeline?** Any `push` or `pull_request` to `main` or `master`.
- **How is the app exposed on Kubernetes?** Via `frontend-service` of type `NodePort` on port `30080` (`http://localhost:30080`).
