# Placement Portal Application (PPA) — API Spec (Flask JSON API)

## Conventions
- Base URL: `/api`
- Content-Type: `application/json` for requests/responses (except file uploads)
- Standard response envelope:
  - Success:
    - `{ "ok": true, "data": <payload> }`
  - Error:
    - `{ "ok": false, "error": { "code": "<CODE>", "message": "<human>", "details": <optional> } }`
- Auth: to be finalized in Phase 1 design (JWT vs cookie session); endpoints below assume token-style auth headers, but can be adapted.

## Auth domains
Admin is a hard boundary. There are separate auth endpoints and separate credentials for:
- **Admin**: `/api/admin/*`
- **User (Student/Company)**: `/api/auth/*` and role-specific namespaces

## Authentication approach (Phase 1 decision)
Two viable approaches for Vue + Flask API:
- **JWT (recommended for SPA)**:
  - Access token in `Authorization: Bearer <token>`
  - Optional refresh token (httpOnly cookie)
  - Requires token invalidation strategy (short TTL + refresh rotation)
- **Cookie sessions**:
  - Server-side sessions (signed cookie) + CSRF protection for state-changing requests

This spec is written in a token-friendly manner; if cookie sessions are chosen, replace `Authorization` header requirements with cookie + CSRF token requirements.

## 1) Admin auth (hard boundary)
### POST `/api/admin/auth/login`
Request:
```json
{ "username": "admin", "password": "admin123" }
```
Response 200:
```json
{ "ok": true, "data": { "admin": { "id": 1, "username": "admin" }, "token": "<JWT>" } }
```
Errors:
- `INVALID_CREDENTIALS`

### POST `/api/admin/auth/logout`
Auth: admin required
Response 200:
```json
{ "ok": true, "data": { "logged_out": true } }
```

### GET `/api/admin/me`
Auth: admin required
Response 200:
```json
{ "ok": true, "data": { "id": 1, "username": "admin" } }
```

## 2) User auth (Student/Company)
### POST `/api/auth/register/student`
Request:
```json
{
  "username": "alice",
  "email": "alice@example.com",
  "password": "secret123",
  "full_name": "Alice Doe",
  "roll_number": "CS21XXX",
  "cgpa": 8.2,
  "branch": "CSE",
  "graduation_year": 2027,
  "phone": "9999999999"
}
```
Response 201:
```json
{ "ok": true, "data": { "user_id": 10, "role": "student" } }
```
Errors:
- `USERNAME_TAKEN`
- `EMAIL_TAKEN`
- `ROLL_NUMBER_TAKEN`
- `VALIDATION_ERROR`

### POST `/api/auth/register/company`
Request:
```json
{
  "username": "acme",
  "email": "hr@acme.com",
  "password": "secret123",
  "name": "Acme Corp",
  "description": "…",
  "website": "https://acme.com",
  "industry": "Software",
  "location": "Bengaluru"
}
```
Response 201:
```json
{ "ok": true, "data": { "user_id": 20, "role": "company", "approval_status": "pending" } }
```
Errors:
- `USERNAME_TAKEN`
- `EMAIL_TAKEN`
- `COMPANY_NAME_TAKEN`
- `VALIDATION_ERROR`

### POST `/api/auth/login`
Request:
```json
{ "username": "alice", "password": "secret123" }
```
Response 200:
```json
{
  "ok": true,
  "data": {
    "token": "<JWT>",
    "user": { "id": 10, "username": "alice", "role": "student", "status": "active" },
    "company": null,
    "student": { "cgpa": 8.2 }
  }
}
```
Errors:
- `INVALID_CREDENTIALS`
- `ACCOUNT_DISABLED`
- `COMPANY_NOT_APPROVED`
- `STUDENT_BLACKLISTED`

### GET `/api/me`
Auth: user required
Response 200:
```json
{ "ok": true, "data": { "user": { "id": 10, "username": "alice", "role": "student" } } }
```

## 3) Admin management endpoints
### GET `/api/admin/stats`
Auth: admin required
Cache: yes (Redis, short TTL)
Response 200:
```json
{ "ok": true, "data": { "total_students": 100, "pending_companies": 3, "pending_drives": 5, "total_applications": 250 } }
```

### GET `/api/admin/companies?status=pending&search=acme&page=1`
Auth: admin required
Response 200:
```json
{ "ok": true, "data": { "items": [ { "id": 1, "name": "Acme Corp", "approval_status": "pending" } ], "page": 1, "pages": 1 } }
```

### POST `/api/admin/companies/{company_id}/decision`
Auth: admin required
Request:
```json
{ "action": "approve", "notes": "Verified." }
```
Response 200:
```json
{ "ok": true, "data": { "company_id": 1, "approval_status": "approved" } }
```
Errors:
- `INVALID_STATE_TRANSITION`

### GET `/api/admin/drives?status=pending&page=1`
Auth: admin required

### POST `/api/admin/drives/{drive_id}/decision`
Auth: admin required
Request:
```json
{ "action": "approve", "notes": "OK" }
```

### GET `/api/admin/students?search=alice&page=1`
Auth: admin required

### POST `/api/admin/students/{student_id}/toggle-blacklist`
Auth: admin required
Response:
```json
{ "ok": true, "data": { "student_id": 5, "is_blacklisted": true } }
```

### GET `/api/admin/applications?page=1&status=shortlisted`
Auth: admin required

## 4) Company endpoints
### GET `/api/company/stats`
Auth: company required (approved only)
Cache: yes (Redis, short TTL)

### GET `/api/company/drives?page=1&status=all`
Auth: company required (approved only)

### POST `/api/company/drives`
Auth: company required (approved only)
Request:
```json
{
  "title": "SDE Intern",
  "description": "…",
  "job_role": "SDE Intern",
  "salary_package": "12 LPA",
  "location": "Remote",
  "min_cgpa": 7.5,
  "eligible_branches": ["CSE","IT"],
  "application_deadline": "2026-05-01T12:00:00Z",
  "drive_date": "2026-05-15T09:00:00Z"
}
```
Response 201:
```json
{ "ok": true, "data": { "id": 10, "approval_status": "pending" } }
```

### PATCH `/api/company/drives/{drive_id}`
Auth: company required (owner only)

### DELETE `/api/company/drives/{drive_id}`
Auth: company required (owner only, only if no applications)

### GET `/api/company/drives/{drive_id}/applicants?status=all`
Auth: company required (owner only)

### POST `/api/company/applications/{application_id}/status`
Auth: company required (drive owner only)
Request:
```json
{ "status": "shortlisted", "notes": "Round 1 cleared." }
```
Errors:
- `INVALID_STATE_TRANSITION`

## 5) Student endpoints
### GET `/api/student/stats`
Auth: student required

### GET `/api/student/profile`
Auth: student required

### PATCH `/api/student/profile`
Auth: student required
Request:
```json
{ "full_name": "Alice Doe", "cgpa": 8.5, "phone": "9999999999" }
```

### POST `/api/student/profile/resume`
Auth: student required
Content-Type: `multipart/form-data`
Form fields:
- `resume`: file
Response 200:
```json
{ "ok": true, "data": { "resume_uploaded": true, "resume_path": "…" } }
```

### GET `/api/drives?page=1&search=sde&min_cgpa=7.0`
Auth: student required
Cache: yes (Redis, short TTL)
Notes:
- Only approved, non-expired drives returned.

### GET `/api/drives/{drive_id}`
Auth: student required
Notes:
- Includes `is_eligible` + eligibility reasons.

### POST `/api/drives/{drive_id}/apply`
Auth: student required
Response 201:
```json
{ "ok": true, "data": { "application_id": 123, "status": "pending" } }
```
Errors:
- `ALREADY_APPLIED`
- `NOT_ELIGIBLE`
- `DEADLINE_PASSED`

### GET `/api/student/applications?status=all`
Auth: student required

## 6) Async jobs (Phase 6)
### POST `/api/admin/jobs/csv-export`
Auth: admin required
Request:
```json
{ "entity": "applications", "filters": { "status": "shortlisted" } }
```
Response 202:
```json
{ "ok": true, "data": { "job_run_id": 1, "status": "queued" } }
```

### GET `/api/admin/jobs/{job_run_id}`
Auth: admin required

