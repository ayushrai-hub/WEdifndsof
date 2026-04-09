## Overview
- Flask-based placement portal with 3 roles (Admin/Company/Student), Bootstrap/Jinja frontend, SQLite DB, and resume uploads.
- Local dev entrypoint is `placement_portal/run.py` which uses the app factory `app:create_app()`.

## Architecture
- **App factory**: `placement_portal/app/__init__.py` (`create_app()`)
  - Initializes `db` (Flask-SQLAlchemy) and `login_manager` (Flask-Login)
  - Registers blueprints: `main`, `auth`, `admin`, `company`, `student`
  - Creates tables and seeds admin user on startup (`seed_admin()`)
- **Models**: `placement_portal/app/models.py` (Admin/Student/Company/PlacementDrive/Application + enums)
- **Routes**: `placement_portal/app/routes/*.py`
- **Forms**: `placement_portal/app/forms.py` (Flask-WTF/WTForms)
- **Uploads**: `placement_portal/uploads/resumes/`

## Key Findings (Phase 0)
- **Current UI layer**: Server-rendered pages using Jinja templates + Bootstrap (no Vue frontend present).
- **Current backend style**: Monolithic Flask web app (no dedicated JSON API layer).
- **Infra present**: SQLite via Flask-SQLAlchemy; tables created at app startup (`db.create_all()`).
- **Infra missing vs target**: No Redis, Celery worker, caching layer, Docker/Docker Compose, `.env` configuration.

## Non-Negotiable Constraints (Requirements)
- **Backend**: Flask must be used as a **JSON API** (not server-rendered UI).
- **Frontend**: VueJS must be used for the **UI** (Vue CLI only if required).
- **Templates**: Jinja2 may be used **only as a minimal entry-point shell** (e.g., CDN bootstrap of Vue) and **must not** implement UI pages.
- **Styling**: Bootstrap only (no other CSS frameworks).
- **Database**: SQLite only.
- **Caching**: Redis required.
- **Async/batch jobs**: Celery + Redis required.
- **Admin boundary**: Admin is a **separate superuser** and must be kept as a **hard boundary** (separate from the unified user model for students/companies).

## Known Issues / Risks (Phase 0)
- **Company routes bug**: `placement_portal/app/routes/company.py` uses `current_user` without importing it (will error at runtime).
- **Missing template**: `student.application_detail` route exists but `app/templates/student/application_detail.html` is absent.
- **Enum query mismatch risk**: Some queries compare enum columns to strings (e.g., admin dashboard shortlisted/selected counts), which may be incorrect depending on SQLAlchemy enum configuration.

## New Implementation (in progress)
- **New structure**: `backend/` (Flask JSON API), `frontend/` (Vue + Bootstrap), `worker/` (Celery), `docs/`.
- **Compose**: `docker-compose.yml` defines `backend`, `frontend`, `redis`, `worker` and a shared volume `ppa_data:/data` for SQLite + uploads.
- **Auth direction**: JWT with separate secrets/namespaces for **admin** vs **users** to keep the admin boundary hard.
- **API port**: host **5002** → container 5000 (avoids macOS port 5000 conflicts).
- **Features in new backend**: unified `users` + `students`/`companies`, admin table separate, drives CRUD (company), student drive list/detail, apply + applications, eligibility (CGPA + branch + deadline + blacklist), Redis cache for admin stats + student drive list (pattern invalidation `student:drives:v1*`), student profile + resume upload to `UPLOAD_DIR`.
- **Frontend (Vue 3 + Vite + Bootstrap 5)**: Pinia (toast + auth helpers), axios clients in `src/services/` with 401 redirects, shared shell (`AppShell` + `NavbarComponent` + responsive `SidebarComponent` offcanvas), design tokens in `src/assets/styles/variables.css` (tune to Stitch). Routes: `/login`, `/register/*`, `/admin/login`, `/admin/dashboard|companies|students|drives|applications`, `/company/dashboard|drives|drives/create|drives/:id/applications`, `/student/dashboard|drives|drives/:id|applications|profile`; legacy `/drives` redirects to `/student/drives`. Dead Jinja UI replaced by this SPA calling Flask JSON API on `VITE_API_BASE_URL` (default `http://localhost:5002`).
- **Tests**: `backend/tests/` pytest (run via Docker backend image); see root README.

## Local Development
- **Python**: 3.8+ (works with newer versions)
- **Install**:
  - `cd placement_portal && python3 -m venv venv && source venv/bin/activate`
  - `pip install -r requirements.txt`
- **Run**:
  - `python run.py`
  - If port 5000 is busy (common on macOS via ControlCenter), run with `PORT=5001 python run.py`
- **URL**: `http://127.0.0.1:5001` (or `:5000` if free)

## Configuration
- `placement_portal/app/config.py`
  - **DB**: `DATABASE_URL` (default `sqlite:///.../placement_portal.db`)
  - **Secrets**: `SECRET_KEY` (default provided; change for prod)
  - **Admin**: default `admin/admin123` (change for prod)

## Known Gotchas
- **Two SQLAlchemy instances bug**: ensure the project uses a single `db` instance from `app/__init__.py` (models must import `db` from `app`).
- **PyPI SSL verification errors**: if pip fails with `CERTIFICATE_VERIFY_FAILED`, install may require trusted-host flags (dev machine/environment-specific).

## User Defined Namespaces
- 
