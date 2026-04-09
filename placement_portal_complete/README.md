# Placement Portal (PPA) — production-style local stack

Flask JSON API + Vue 3 (Vite) + SQLite + Redis + Celery.

## Prerequisites

- Docker Desktop (daemon running)

## Run

```bash
cd placement_portal_complete
docker compose up -d --build
```

## URLs

| Service   | URL |
|-----------|-----|
| Frontend  | http://localhost:5173 |
| Backend   | http://localhost:5002 |
| Redis     | localhost:6379 |

**Note:** Port `5000` is often taken on macOS (AirPlay / Control Center). This project maps the API to **5002**.

## Default admin (hard boundary)

- Username: `admin`
- Password: `admin123`  
- Log in from the UI: **Admin** → `/admin/login`, or `POST /api/admin/auth/login`.

## Environment

Copy `.env.example` and adjust if needed. Compose already sets `VITE_API_BASE_URL=http://localhost:5002` for the frontend container.

## Legacy app

The older Jinja-based demo lives under `placement_portal/` and is **not** the main stack.

## Audit & roadmap

See **[docs/AUDIT.md](docs/AUDIT.md)** for what works, gaps, security notes, and remaining work.

## Backend tests (pytest)

Run in the same environment as production (recommended — avoids local Python/arch issues):

```bash
docker compose build backend
docker run --rm \
  -e DATABASE_URL=sqlite:////tmp/test.db \
  -e FLASK_SECRET_KEY=test \
  -e ADMIN_JWT_SECRET=a \
  -e USER_JWT_SECRET=u \
  -e JWT_ISSUER=pytest \
  -e UPLOAD_DIR=/tmp/u \
  -v "$(pwd)/backend:/app" -w /app \
  placement_portal_complete-backend \
  bash -lc 'pip install -q pytest && PYTHONPATH=. python -m pytest tests/ -v'
```

Or from `backend/` with a venv where `pip install -r requirements.txt` succeeds: `PYTHONPATH=. python -m pytest tests/ -v`.
