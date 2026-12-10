# ChemVision AI — Deployment Guide

Status: **Deployment configuration prepared and verified locally; live remote hosting has not been executed** (no remote hosting credentials provided).

## 1. Architecture & Requirements

- **Frontend**: Static HTML5 / CSS3 / Vanilla JS (`home.html`, `signup.html`, `dashboard.html`, `studio.html`, `flashcards.html`, `quiz.html`, `visualizer.html`, `profile.html`, `app.css`, `theme-polish.css`, `js/`).
- **Backend**: Python 3.12 + FastAPI + Uvicorn + SQLAlchemy 2.0 + RDKit 2024.9.4 + OpenCV + EasyOCR.
- **Database**: SQLite (`backend/app.db`) for single-node academic demos; PostgreSQL 16 (`postgresql+psycopg://...`) recommended for multi-worker production.
- **Persistent Storage**: Writable volume required for `UPLOAD_DIR` (uploaded images) and `EASYOCR_MODEL_DIR` (EasyOCR weights).
- **Optional ML Dependencies**: `ml/requirements.txt` (`torch`, `torchvision`) is needed only if running auxiliary EfficientNet-B0 / Faster R-CNN inference or retraining. When absent, `ml_classifier.py` degrades cleanly without breaking API startup.

## 2. Local Setup

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Start the API and static server in two terminals:

```powershell
# Terminal 1 (from backend/)
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# Terminal 2 (from repo root)
python -m http.server 8080
```

Open `http://127.0.0.1:8080/home.html` and check `http://127.0.0.1:8000/health`.

## 3. One-Click Render Deployment (`render.yaml` + `Dockerfile`)

ChemVision AI is configured as a **single-origin full-stack Docker service** on Render (serving both the interactive HTML/CSS/Three.js frontend and the FastAPI + RDKit + EasyOCR backend under one HTTPS URL):

- [`Dockerfile`](../Dockerfile) — Python 3.12 container that installs CPU-only PyTorch before `backend/requirements.txt` (avoiding 2.5 GB CUDA bloat), bundles backend + frontend (`*.html`, `js/`, `theme-polish.css`, `app.css`), respects Render's dynamic `$PORT` and `$WEB_CONCURRENCY` (default `1` for Free-tier 512 MB RAM safety), and exposes `/health`.
- [`.dockerignore`](../.dockerignore) — Excludes `.venv`, local `app.db`, local `uploads/`, `.env`, `.git`, and large local ML checkpoints from Docker builds.
- [`render.yaml`](../render.yaml) — Render Blueprint provisioning `chemvision-ai` (Docker Web Service, `plan: free`) + `chemvision-db` (PostgreSQL, `plan: free`).
- `backend/app/core/config.py` automatically normalizes Render's `postgres://` / `postgresql://` connection string to `postgresql+psycopg://` and reads Render's automatic `RENDER_EXTERNAL_URL` for HTTPS CORS origins.
- `backend/app/main.py` serves allowlisted frontend files (`/`, `/home.html`, `/dashboard.html`, `/visualizer.html`, `/studio.html`, `/flashcards.html`, `/quiz.html`, `/profile.html`, `/signup.html`, `/js/*`, `/theme-polish.css`, `/app.css`) while blocking `backend/`, `.env`, and config files (`404`).

### Deploy on Render Steps
1. Push your latest commit to GitHub (`https://github.com/MEETAL-GAIKWAD/updatedchemvision`).
2. Open the Render Blueprint link: `https://render.com/deploy?repo=https://github.com/MEETAL-GAIKWAD/updatedchemvision` (or in Render Dashboard click **New + → Blueprint** and select `MEETAL-GAIKWAD/updatedchemvision`).
3. Click **Apply** — Render builds the Docker image, provisions PostgreSQL (`chemvision-db`), generates `JWT_SECRET_KEY`, and verifies `/health`.
4. Open the live `https://chemvision-ai.onrender.com` URL and verify signup, Dashboard, 3D Visualizer, Studio, Flashcards, and Quizzes.
   *(Note: Render Free tier uses ephemeral `/tmp` storage and sleeps after 15 minutes of inactivity; upgrade `plan: starter` and uncomment the `disk:` block in `render.yaml` for always-on persistent image storage.)*

## 4. Containerized Local / VPS Deployment (Docker Compose + Nginx + PostgreSQL)

Provided files at repository root:
- [`docker-compose.yml`](../docker-compose.yml) — Orchestrates `db` (PostgreSQL 16), `api` (FastAPI), and `web` (Nginx static host + `/api/` reverse proxy).
- [`nginx.conf`](../nginx.conf) — Serves static pages, adds security headers, enforces 10 MB upload ceiling, and proxies `/api/` and `/health` to `api:8000`.

Run with Docker Compose:

```bash
export POSTGRES_PASSWORD="<strong-db-password>"
export JWT_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
export FRONTEND_ORIGINS="https://your-domain.example.com"
docker compose up -d --build
```

Because `js/api.js` automatically defaults `API_BASE` to `window.location.origin` on non-localhost hosts (and falls back to `http://127.0.0.1:8000` locally), both the single-container Render service and Nginx reverse-proxy setup work without manual JS edits. If hosting frontend and API on separate domains, set `window.CHEMVISION_API_BASE` before loading `js/api.js`.

## 4. Required Production Environment Variables

| Variable | Required Value |
|---|---|
| `ENVIRONMENT` | `production` (enforces non-placeholder JWT secret and HTTPS-only `FRONTEND_ORIGINS`) |
| `DATABASE_URL` | `postgresql+psycopg://user:pass@host:5432/chemvision` |
| `JWT_SECRET_KEY` | High-entropy random secret (`secrets.token_urlsafe(48)`) |
| `FRONTEND_ORIGINS` | Exact comma-separated HTTPS origins (no `null` or `http://localhost`) |
| `UPLOAD_DIR` | Persistent mounted directory (e.g. `/app/backend/uploads`) |
| `EASYOCR_MODEL_DIR` | Persistent cache directory for EasyOCR weights (optional) |
| `MAX_UPLOAD_MB` | `8` |

## 5. Database Backup & Recovery

- **SQLite Backup**: Run [`scripts/backup_db.ps1`](../scripts/backup_db.ps1) to snapshot `backend/app.db` and `backend/uploads/` into timestamped folders under `backups/`.
- **PostgreSQL Backup**: Schedule `pg_dump "$DATABASE_URL" > chemvision_$(date +%F).sql` alongside snapshots of the `upload_data` volume.
- **Schema Preservation**: `ensure_schema_columns()` safely adds new columns on startup without dropping existing user or reaction rows. Before future major schema changes, introduce Alembic migrations tested against a backup copy.

## 6. Remaining Manual Steps for Remote Hosting

1. Choose a host (Render via `render.yaml`, Railway, Fly.io, or a VPS with Docker Compose).
2. Provision PostgreSQL and a persistent disk volume for uploads.
3. Configure TLS/HTTPS and set `ENVIRONMENT=production`, `JWT_SECRET_KEY`, `DATABASE_URL`, and `FRONTEND_ORIGINS`.
4. Verify `/health`, signup/login, image upload, and 3D visualizer rendering against the live HTTPS domain.
