# Placement Portal — Codebase audit & status

**Date:** 2026-04-09  
**Scope:** `backend/`, `frontend/`, `worker/`, `docker-compose.yml`, `docs/` (new stack). Legacy `placement_portal/` is out of scope for production but noted below.

---

## Executive summary

The **new stack** delivers a working **Flask JSON API + Vue 3 + SQLite + Redis + Celery** system with **role separation** (admin hard boundary vs unified user table for student/company), **JWT auth** (separate secrets for admin vs users), **placement drives**, **applications**, **eligibility rules**, **Redis-backed caching** for hot reads, and **Docker Compose** for local operation.

**Recent fix (this audit cycle):** Role-aware **SPA navigation** — after login, users are routed to **Student dashboard**, **Company dashboard**, or **Admin panel**; the navbar shows **only the relevant links** for that role; sessions **hydrate** from `/api/me` and `/api/admin/me` on refresh.

---

## What is working

| Area | Status | Notes |
|------|--------|--------|
| Docker Compose | OK | `redis`, `backend` (:5002), `frontend` (:5173), `worker` |
| SQLite | OK | File on volume `ppa_data:/data`; `db.create_all()` on startup |
| Admin auth | OK | `POST /api/admin/auth/login`, JWT with `ADMIN_JWT_SECRET`, `sub=admin:id` |
| User auth | OK | Register student/company, login, `USER_JWT_SECRET`, `sub=user:id` + `role` claim |
| Admin panel API | OK | Stats, companies/drives lists, approve/reject, blacklist toggle |
| Company drives | OK | CRUD-ish (create, list, patch, delete rules), pending → admin approve |
| Student drives | OK | List/detail, eligibility payload on detail |
| Applications | OK | Apply, list mine, company applicants, status transitions |
| Student profile | OK | GET/PATCH profile, resume upload to `UPLOAD_DIR` |
| Dashboard stats API | OK | `GET /api/student/stats`, `GET /api/company/stats` |
| Redis cache | OK | Admin stats + student drive list (TTL + pattern invalidation) |
| Celery worker | OK | Connects to Redis; placeholder tasks registered |
| Vue UI | OK | Home, role nav, dashboards, guarded routes, post-login redirects |
| CORS | OK | Configurable `CORS_ORIGINS` for dev |

---

## What is partially done / gaps

| Item | Effort | Detail |
|------|--------|--------|
| **Automated tests** | Medium | **Backend:** `backend/tests/` (pytest) — health, admin login/me, student register/login/stats. Run inside Docker image (see README). **Frontend:** no Jest/Vitest yet |
| **Migrations** | Medium | Flask-Migrate present but flow relies on `create_all()`; schema evolution not formalized |
| **Celery “Phase 6” jobs** | Medium–High | `daily_reminder`, `monthly_report`, `csv_export` are stubs; no beat schedule, no `JobRun` wiring from API |
| **Notifications** | Medium | No email/in-app notification system for job completion |
| **Production WSGI** | Low | Backend uses Flask dev server in container; swap to **gunicorn** for real prod |
| **Refresh tokens** | Optional | Single short-lived access JWT only; no rotation/revocation list |
| **Rate limiting / lockout** | Low | Not implemented on login endpoints |
| **HTTPS / cookies** | N/A local | Documented for deploy; current stack uses Bearer tokens + CORS |
| **Legacy `placement_portal/`** | — | Old Jinja app; **do not mix** with new API URLs; can confuse operators |

---

## Known issues & mitigations

1. **macOS port 5000** often conflicts with Control Center → compose maps API to **5002** (documented in root `README.md`).
2. **Two sessions** (admin + user): Logging in as one role **clears the other** on the login forms; if both tokens were set manually, both blocks can appear in the nav until one logs out.
3. **JWT in localStorage** — standard SPA tradeoff; XSS would be a risk → keep dependencies updated; consider httpOnly cookie + CSRF for hardening later.
4. **Company register** cannot log in until **admin approves** — by design; UI should say so (company registration page can be improved with copy).

---

## Security checklist (current)

| Control | Status |
|---------|--------|
| Password hashing (Werkzeug) | Yes |
| Separate admin table + JWT secret | Yes |
| RBAC on API (`admin_required`, `user_required`) | Yes |
| SQLAlchemy parameterised queries | Yes |
| Upload extension allowlist + `secure_filename` | Yes |
| CORS allowlist | Yes (env) |
| Default admin password in compose | **Change for any shared demo** |

---

## How to run (operator)

```bash
cd placement_portal_complete
docker compose up -d --build
```

- **Frontend:** http://localhost:5173  
- **API:** http://localhost:5002  
- **Admin:** `/admin/login` → `admin` / `admin123` (change via env)  
- **Student:** register or login → **Student dashboard** at `/student`  
- **Company:** register → admin approves → login → **Company dashboard** at `/company`

---

## Effort estimate (remaining to “all requirements”)

| Workstream | Rough size |
|------------|------------|
| Pytest + API integration tests | 1–2 days |
| Celery beat + real jobs + `JobRun` UI/API | 1–2 days |
| Gunicorn + health/readiness in Docker | 0.5 day |
| DB migrations workflow | 0.5–1 day |
| Polish: company pending UX, error toasts, loading states | 1 day |

---

## Files touched for role-based UI (reference)

- `frontend/src/router.js` — guards + `logoutUser` / `logoutAdmin`
- `frontend/src/session.js` — reactive `session` + persistence
- `frontend/src/App.vue` — role-based navbar
- `frontend/src/pages/Login.vue`, `AdminLogin.vue`, `RegisterStudent.vue`
- `frontend/src/pages/StudentDashboard.vue`, `CompanyDashboard.vue`, `Home.vue`
- `backend/app/routes/student_profile.py` — `GET /api/student/stats`
- `backend/app/routes/company_drives.py` — `GET /api/company/stats`
- `backend/app/routes/admin.py` — `GET /api/admin/me`

---

*This document is the single source of truth for audit status until the next milestone.*
