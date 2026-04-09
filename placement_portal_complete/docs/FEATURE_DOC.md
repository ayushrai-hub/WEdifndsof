# Placement Portal Application (PPA) — Feature Breakdown

This document decomposes PPA into features and sub-features, aligned to the required implementation order:
1) Auth system
2) Admin dashboard
3) Company system
4) Student system
5) Placement drives
6) Applications
7) Search & filtering
8) Eligibility validation
9) Status workflows

## 1) Authentication system
### Backend (Flask API)
- Separate auth domains:
  - **Admin auth**: separate endpoints and session/JWT scope; admin accounts created via seed/init only.
  - **User auth (Student/Company)**: registration + login.
- Security requirements:
  - Password hashing
  - Brute-force mitigation (basic rate limiting or lockout strategy; document choice)
  - CSRF considerations (if cookie sessions used)

### Frontend (Vue)
- Public pages:
  - Login
  - Register Student
  - Register Company
- Auth guards on routes based on role and approval status

### Tests
- Auth happy-path + failure cases:
  - Duplicate usernames/emails
  - Wrong password
  - Company pending/rejected cannot access protected pages

## 2) Admin dashboard
### Backend
- Stats endpoints (cacheable):
  - counts of students/companies/drives/applications by status
- Admin activity views:
  - list companies (filter by approval status + search)
  - list drives (filter by approval status)
  - list students (search)
  - list applications (filters)

### Frontend
- Admin layout + nav
- Dashboard cards + tables

### Tests
- RBAC: only admin can access
- Approval actions change state and reflect in stats

## 3) Company system
### Backend
- Company registration (creates company in `PENDING`)
- Company approval gate:
  - only `APPROVED` companies can create drives and view dashboards
- Company profile management (optional for v1; document decision)

### Frontend
- Company dashboard
- “Pending approval” page

### Tests
- Pending company can login (optional) but cannot use protected actions OR cannot login until approved (choose and document)

## 4) Student system
### Backend
- Student registration/login
- Student profile:
  - academic info (CGPA, branch, year, etc.)
  - resume upload (validated)
- Student blacklist/suspend support (admin-only action)

### Frontend
- Student dashboard
- Profile form + resume upload UI

### Tests
- Blacklisted student access blocked
- Resume upload validations

## 5) Placement drives
### Backend
- Company creates drives (always `PENDING` approval initially)
- Admin approves/rejects drives
- Public student drive listing shows only approved drives

### Frontend
- Company: create/edit/list drives
- Admin: approve/reject drives
- Student: list drives + drive details

### Tests
- Only approved drives visible to students
- Deadline validation

## 6) Applications
### Backend
- Student applies to drive:
  - unique constraint (student, drive)
  - eligibility checks
- Company views applicants per drive
- Company updates application status (enforced transitions)

### Frontend
- Student: apply CTA + applications list + application detail
- Company: applicants table + update status form

### Tests
- Duplicate apply prevented
- Status transition rules enforced

## 7) Search & filtering
### Backend
- Search drives by title/company/location/role
- Filter by deadline, min CGPA, branch eligibility
- Admin search on students/companies

### Frontend
- Filters UI with query params

### Tests
- Filtering correctness + pagination

## 8) Eligibility validation
### Backend
- Central eligibility engine/function:
  - CGPA threshold
  - (Optional) branch inclusion
  - (Optional) grad year range
- Return structured reasons (why ineligible) for UI display

### Frontend
- Show eligibility and reasons on drive detail

### Tests
- Boundary tests for CGPA, deadline

## 9) Status workflows
### Backend
- Formalize state transitions for:
  - company approval
  - drive approval
  - application status
- Audit fields:
  - who approved/rejected
  - timestamps
  - notes

### Frontend
- Status badges and history

### Tests
- Invalid transitions rejected with clear error codes/messages

## Cross-cutting features (required later phases)
### Redis caching
- Cache:
  - Admin dashboard stats
  - Drive listing
- Invalidation:
  - on approve/reject actions
  - on create/update drive
  - expiry TTL

### Celery batch jobs (Phase 6)
- Daily reminder
- Monthly report
- CSV export (async)
- Retries + logging + completion notifications (in-app, optionally email if enabled later)

