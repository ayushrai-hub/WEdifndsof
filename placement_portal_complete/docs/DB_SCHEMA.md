# Placement Portal Application (PPA) — Database Schema (SQLite)

## Guiding rules
- SQLite only.
- Admin is a **hard boundary**: stored and authenticated separately from non-admin users.
- Students and Companies share a unified non-admin identity model (so auth/uniqueness constraints are consistent), while still allowing role-specific fields.

## Tables

## 1) `admins` (hard boundary)
Purpose: superuser accounts only.

Columns:
- `id` INTEGER PRIMARY KEY
- `username` TEXT NOT NULL UNIQUE
- `password_hash` TEXT NOT NULL
- `created_at` DATETIME NOT NULL
- `updated_at` DATETIME

Notes:
- No public registration.
- Admin seed/bootstrap creates the initial admin.

## 2) `users` (non-admin unified identity)
Purpose: shared login identity for Students and Companies.

Columns:
- `id` INTEGER PRIMARY KEY
- `username` TEXT NOT NULL UNIQUE
- `email` TEXT NOT NULL UNIQUE
- `password_hash` TEXT NOT NULL
- `role` TEXT NOT NULL CHECK(role IN ('student','company'))
- `status` TEXT NOT NULL CHECK(status IN ('active','disabled')) DEFAULT 'active'
- `created_at` DATETIME NOT NULL
- `updated_at` DATETIME

Indexes:
- unique on `username`
- unique on `email`
- index on `role`

## 3) `students`
Purpose: student-specific profile information.

Columns:
- `id` INTEGER PRIMARY KEY
- `user_id` INTEGER NOT NULL UNIQUE REFERENCES `users`(`id`) ON DELETE CASCADE
- `full_name` TEXT NOT NULL
- `roll_number` TEXT NOT NULL UNIQUE
- `cgpa` REAL NOT NULL CHECK(cgpa >= 0 AND cgpa <= 10)
- `branch` TEXT NOT NULL
- `graduation_year` INTEGER NOT NULL
- `phone` TEXT
- `resume_path` TEXT
- `is_blacklisted` INTEGER NOT NULL DEFAULT 0 CHECK(is_blacklisted IN (0,1))
- `created_at` DATETIME NOT NULL
- `updated_at` DATETIME

## 4) `companies`
Purpose: company-specific profile + approval state.

Columns:
- `id` INTEGER PRIMARY KEY
- `user_id` INTEGER NOT NULL UNIQUE REFERENCES `users`(`id`) ON DELETE CASCADE
- `name` TEXT NOT NULL UNIQUE
- `description` TEXT
- `website` TEXT
- `industry` TEXT
- `location` TEXT
- `approval_status` TEXT NOT NULL CHECK(approval_status IN ('pending','approved','rejected')) DEFAULT 'pending'
- `admin_notes` TEXT
- `approved_by_admin_id` INTEGER REFERENCES `admins`(`id`)
- `approved_at` DATETIME
- `created_at` DATETIME NOT NULL
- `updated_at` DATETIME

Indexes:
- index on `approval_status`

## 5) `placement_drives`
Purpose: drives created by companies, approved by admin.

Columns:
- `id` INTEGER PRIMARY KEY
- `company_id` INTEGER NOT NULL REFERENCES `companies`(`id`) ON DELETE CASCADE
- `title` TEXT NOT NULL
- `description` TEXT NOT NULL
- `job_role` TEXT NOT NULL
- `salary_package` TEXT NOT NULL
- `location` TEXT

Eligibility fields (v1):
- `min_cgpa` REAL NOT NULL DEFAULT 0.0 CHECK(min_cgpa >= 0 AND min_cgpa <= 10)
- `eligible_branches` TEXT  -- comma-separated string or JSON (document in API)
- `eligible_graduation_years` TEXT -- optional (comma-separated or JSON)

Approval fields:
- `approval_status` TEXT NOT NULL CHECK(approval_status IN ('pending','approved','rejected')) DEFAULT 'pending'
- `admin_notes` TEXT
- `approved_by_admin_id` INTEGER REFERENCES `admins`(`id`)
- `approved_at` DATETIME

Timeline:
- `application_deadline` DATETIME NOT NULL
- `drive_date` DATETIME
- `created_at` DATETIME NOT NULL
- `updated_at` DATETIME

Indexes:
- index on `company_id`
- index on `approval_status`
- index on `application_deadline`

## 6) `applications`
Purpose: student applications to drives.

Columns:
- `id` INTEGER PRIMARY KEY
- `student_id` INTEGER NOT NULL REFERENCES `students`(`id`) ON DELETE CASCADE
- `drive_id` INTEGER NOT NULL REFERENCES `placement_drives`(`id`) ON DELETE CASCADE
- `status` TEXT NOT NULL CHECK(status IN ('pending','shortlisted','selected','rejected')) DEFAULT 'pending'
- `company_notes` TEXT
- `applied_at` DATETIME NOT NULL
- `updated_at` DATETIME

Constraints:
- UNIQUE(`student_id`, `drive_id`)

Indexes:
- index on `student_id`
- index on `drive_id`
- index on `status`

## 7) `job_runs` (for Celery jobs audit)
Purpose: record outcomes of async jobs (daily reminders, monthly reports, CSV export).

Columns:
- `id` INTEGER PRIMARY KEY
- `job_type` TEXT NOT NULL CHECK(job_type IN ('daily_reminder','monthly_report','csv_export'))
- `status` TEXT NOT NULL CHECK(status IN ('queued','running','succeeded','failed')) DEFAULT 'queued'
- `requested_by_admin_id` INTEGER REFERENCES `admins`(`id`)
- `requested_by_user_id` INTEGER REFERENCES `users`(`id`)
- `celery_task_id` TEXT
- `input_params_json` TEXT
- `result_meta_json` TEXT
- `error_message` TEXT
- `started_at` DATETIME
- `finished_at` DATETIME
- `created_at` DATETIME NOT NULL

Notes:
- This table is optional for minimal v1, but strongly recommended for production readiness and debugging.

