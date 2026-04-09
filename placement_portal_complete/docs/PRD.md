# Placement Portal Application (PPA) — PRD

## 1) Purpose
Build a production-ready, local-first Placement Portal Application that supports campus placement workflows for **Students** and **Companies**, administered by a separate **Admin superuser system** (hard boundary).

This PRD defines the product behavior and constraints. Implementation must follow the mandatory tech stack and the feature order defined by the execution protocol.

## 2) Non-negotiable constraints
- **Backend**: Flask must be used to provide a **JSON API**.
- **Frontend**: VueJS must be used for the **UI**.
- **Templates**: Jinja2 templates may be used **only for a minimal entry-point shell** (e.g., serving the SPA index if needed). Jinja must **not** implement UI screens.
- **Styling**: Bootstrap only. No other CSS frameworks.
- **Database**: SQLite only.
- **Caching**: Redis required (for caching).
- **Async jobs**: Celery + Redis required (for batch/async jobs).
- **Admin boundary**: Admin is a **separate superuser** system with a **hard boundary** from non-admin users.

## 3) Roles and permissions
### 3.1 Admin (superuser, hard boundary)
Admin is the authority over:
- Approving/rejecting **Company registrations**
- Approving/rejecting **Placement Drives**
- Viewing platform statistics and auditing activity
- Managing Students (e.g., blacklist/suspend)
- Viewing all applications

Admin accounts:
- **No self-registration** through public endpoints/UI.
- Created via **seed/init** process or protected admin-only bootstrap procedure.

### 3.2 Company
- Register for an account (pending approval)
- After approval: create and manage placement drives
- View applicants per drive
- Update application statuses (within allowed transitions)
- View company dashboard stats

### 3.3 Student
- Register/login
- Manage profile, including resume upload
- Browse approved drives, apply if eligible
- Track applications and statuses

## 4) Core entities and definitions
- **Student**: end user applying for drives; has academic profile fields (e.g., CGPA).
- **Company**: employer posting drives; requires admin approval to operate.
- **Placement Drive**: job opportunity posted by company; requires admin approval to be visible.
- **Application**: a Student’s application to a Drive (unique per student+drive).

## 5) Lifecycle rules (state machines)
### 5.1 Company registration lifecycle
- `PENDING` → `APPROVED` | `REJECTED`
- Only Admin can approve/reject.
- A rejected company cannot create drives or access company portal actions.

### 5.2 Placement Drive lifecycle
- `PENDING` → `APPROVED` | `REJECTED`
- Only Admin can approve/reject.
- Only `APPROVED` drives are visible/applicable to students.

### 5.3 Application lifecycle
Statuses:
- `PENDING`, `SHORTLISTED`, `SELECTED`, `REJECTED`

Allowed transitions (company-controlled):
- `PENDING` → `SHORTLISTED` | `REJECTED`
- `SHORTLISTED` → `SELECTED` | `REJECTED`
- `SELECTED` → (terminal)
- `REJECTED` → (terminal)

## 6) Eligibility and validation rules
- A Student can apply only if:
  - Student is not blacklisted/suspended
  - Drive is approved
  - Application deadline not passed
  - Student meets drive eligibility (at minimum: CGPA threshold; optionally: branch, grad year)
- Applications must be unique per (student, drive).

## 7) UI/UX scope (Vue + Bootstrap)
### 7.1 Public pages
- Home/landing
- Login
- Student registration
- Company registration

### 7.2 Admin portal
- Admin login
- Dashboard (stats)
- Company approvals
- Drive approvals
- Student management
- Applications overview

### 7.3 Company portal
- Company dashboard
- Drives list/create/edit
- Applicants list per drive
- Update application status

### 7.4 Student portal
- Student dashboard
- Profile + resume upload
- Drives list + drive detail
- Apply action
- Applications list + detail

## 8) Non-functional requirements
- **Local run**: whole system must run locally.
- **Security**:
  - Password hashing (never store plaintext)
  - Role-based access control enforced server-side
  - Validation errors returned as structured JSON for the Vue UI
  - File upload validation (type/size), safe filename storage
- **Reliability**:
  - Clear error handling and consistent API responses
  - Async jobs with retries and logs
- **Performance**:
  - Redis caching for high-read endpoints (dashboard stats, drive listing)
  - Cache invalidation/expiry strategies documented

## 9) Out of scope (for initial release unless required later)
- Multi-tenant colleges
- Payment systems
- External identity providers
- Multiple resumes per student

## 10) Success criteria (demo-ready checklist)
- Admin can approve companies and drives end-to-end.
- Company can create drives and manage application statuses.
- Student can register, upload resume, browse drives, apply, and track status.
- Redis caching demonstrably applied to at least dashboard stats + drive listing.
- Celery jobs run locally via worker and record outcomes.
- No broken routes/flows; app is runnable by a fresh clone on a laptop.

