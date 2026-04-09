from __future__ import annotations

from datetime import datetime

from .db import db


class Admin(db.Model):
    __tablename__ = "admins"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'student' | 'company'
    status = db.Column(db.String(20), nullable=False, default="active")  # 'active' | 'disabled'
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime)

    student = db.relationship("Student", backref="user", uselist=False, cascade="all, delete-orphan")
    company = db.relationship("Company", backref="user", uselist=False, cascade="all, delete-orphan")


class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True, index=True)

    full_name = db.Column(db.String(120), nullable=False)
    roll_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    cgpa = db.Column(db.Float, nullable=False)
    branch = db.Column(db.String(50), nullable=False)
    graduation_year = db.Column(db.Integer, nullable=False)
    phone = db.Column(db.String(20))
    resume_path = db.Column(db.String(255))

    is_blacklisted = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime)


class Company(db.Model):
    __tablename__ = "companies"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True, index=True)

    name = db.Column(db.String(120), unique=True, nullable=False, index=True)
    description = db.Column(db.Text)
    website = db.Column(db.String(255))
    industry = db.Column(db.String(100))
    location = db.Column(db.String(100))

    approval_status = db.Column(db.String(20), nullable=False, default="pending")  # pending|approved|rejected
    admin_notes = db.Column(db.Text)
    approved_by_admin_id = db.Column(db.Integer, db.ForeignKey("admins.id"))
    approved_at = db.Column(db.DateTime)

    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime)


class PlacementDrive(db.Model):
    __tablename__ = "placement_drives"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False, index=True)

    company = db.relationship("Company", backref=db.backref("drives", lazy="dynamic"))

    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    job_role = db.Column(db.String(100), nullable=False)
    salary_package = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100))

    min_cgpa = db.Column(db.Float, nullable=False, default=0.0)
    eligible_branches = db.Column(db.Text)
    eligible_graduation_years = db.Column(db.Text)

    approval_status = db.Column(db.String(20), nullable=False, default="pending")
    admin_notes = db.Column(db.Text)
    approved_by_admin_id = db.Column(db.Integer, db.ForeignKey("admins.id"))
    approved_at = db.Column(db.DateTime)

    application_deadline = db.Column(db.DateTime, nullable=False)
    drive_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime)


class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False, index=True)
    drive_id = db.Column(db.Integer, db.ForeignKey("placement_drives.id"), nullable=False, index=True)

    student = db.relationship("Student", backref=db.backref("applications", lazy="dynamic"))
    placement_drive = db.relationship("PlacementDrive", backref=db.backref("applications", lazy="dynamic"))

    status = db.Column(db.String(20), nullable=False, default="pending")  # pending|shortlisted|selected|rejected
    company_notes = db.Column(db.Text)
    applied_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime)

    __table_args__ = (
        db.UniqueConstraint("student_id", "drive_id", name="uq_student_drive"),
    )


class JobRun(db.Model):
    __tablename__ = "job_runs"

    id = db.Column(db.Integer, primary_key=True)
    job_type = db.Column(db.String(30), nullable=False)  # daily_reminder|monthly_report|csv_export
    status = db.Column(db.String(20), nullable=False, default="queued")  # queued|running|succeeded|failed

    requested_by_admin_id = db.Column(db.Integer, db.ForeignKey("admins.id"))
    requested_by_user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    celery_task_id = db.Column(db.String(100))

    input_params_json = db.Column(db.Text)
    result_meta_json = db.Column(db.Text)
    error_message = db.Column(db.Text)

    started_at = db.Column(db.DateTime)
    finished_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

