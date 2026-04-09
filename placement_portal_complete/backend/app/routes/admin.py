from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime

from flask import Blueprint, g, request
from sqlalchemy import or_

from ..authz import admin_required
from ..cache import cache_del, cache_del_pattern, cache_get_json, cache_set_json
from ..db import db
from ..http import err, ok
from ..models import Application, Company, PlacementDrive, Student, User

bp = Blueprint("admin", __name__, url_prefix="/api/admin")

CACHE_TTL_SECONDS = 30
STATS_CACHE_KEY = "admin:stats:v2"


@bp.get("/me")
@admin_required
def admin_me():
    return ok({"admin": {"id": g.admin.id, "username": g.admin.username}})


def _drives_created_by_month_last_6() -> tuple[list[str], list[int]]:
    """Calendar months for last 6 months (oldest first) and drive creation counts."""
    now = datetime.utcnow()
    months: list[tuple[int, int]] = []
    y, m = now.year, now.month
    for _ in range(6):
        months.append((y, m))
        m -= 1
        if m == 0:
            m = 12
            y -= 1
    months.reverse()
    labels = [f"{yy}-{mm:02d}" for yy, mm in months]
    counts: dict[tuple[int, int], int] = defaultdict(int)
    start_y, start_m = months[0]
    for d in PlacementDrive.query.filter(PlacementDrive.created_at >= datetime(start_y, start_m, 1)).all():
        counts[(d.created_at.year, d.created_at.month)] += 1
    return labels, [counts[k] for k in months]


@bp.get("/stats")
@admin_required
def stats():
    cached = cache_get_json(STATS_CACHE_KEY)
    if cached is not None:
        return ok(cached)

    app_status = dict(Counter(a.status for a in Application.query.all()))
    chart_labels, chart_values = _drives_created_by_month_last_6()

    data = {
        "total_students": Student.query.count(),
        "total_companies": Company.query.count(),
        "pending_companies": Company.query.filter_by(approval_status="pending").count(),
        "approved_companies": Company.query.filter_by(approval_status="approved").count(),
        "total_drives": PlacementDrive.query.count(),
        "pending_drives": PlacementDrive.query.filter_by(approval_status="pending").count(),
        "approved_drives": PlacementDrive.query.filter_by(approval_status="approved").count(),
        "total_applications": Application.query.count(),
        "applications_by_status": app_status,
        "drives_by_month_labels": chart_labels,
        "drives_by_month_counts": chart_values,
    }
    cache_set_json(STATS_CACHE_KEY, data, CACHE_TTL_SECONDS)
    return ok(data)


@bp.get("/companies")
@admin_required
def list_companies():
    status = request.args.get("status", "all")
    search = request.args.get("search", "")

    q = Company.query
    if status != "all":
        q = q.filter_by(approval_status=status)
    if search:
        q = q.filter(Company.name.contains(search))

    items = q.order_by(Company.created_at.desc()).limit(200).all()
    return ok(
        {
            "items": [
                {
                    "id": c.id,
                    "user_id": c.user_id,
                    "name": c.name,
                    "approval_status": c.approval_status,
                    "created_at": c.created_at.isoformat(),
                }
                for c in items
            ]
        }
    )


@bp.post("/companies/<int:company_id>/decision")
@admin_required
def decide_company(company_id: int):
    body = request.get_json(silent=True) or {}
    action = body.get("action")
    notes = body.get("notes")
    if action not in ("approve", "reject"):
        return err("VALIDATION_ERROR", "action must be 'approve' or 'reject'.", 422)

    from flask import g

    company = Company.query.get_or_404(company_id)
    if company.approval_status not in ("pending", "approved", "rejected"):
        return err("VALIDATION_ERROR", "Unknown company approval_status.", 422)

    company.approval_status = "approved" if action == "approve" else "rejected"
    company.admin_notes = notes
    company.approved_by_admin_id = g.admin.id
    company.approved_at = datetime.utcnow()
    db.session.commit()

    cache_del(STATS_CACHE_KEY)
    cache_del_pattern("student:drives:v1*")
    return ok({"company_id": company.id, "approval_status": company.approval_status})


@bp.post("/students/<int:student_id>/toggle-blacklist")
@admin_required
def toggle_blacklist(student_id: int):
    student = Student.query.get_or_404(student_id)
    student.is_blacklisted = not bool(student.is_blacklisted)
    db.session.commit()
    cache_del(STATS_CACHE_KEY)
    return ok({"student_id": student.id, "is_blacklisted": student.is_blacklisted})


@bp.get("/drives")
@admin_required
def list_drives():
    status = request.args.get("status", "all")
    q = PlacementDrive.query
    if status != "all":
        q = q.filter_by(approval_status=status)
    items = q.order_by(PlacementDrive.created_at.desc()).limit(200).all()
    return ok(
        {
            "items": [
                {
                    "id": d.id,
                    "company_id": d.company_id,
                    "company_name": d.company.name if d.company else "",
                    "title": d.title,
                    "job_role": d.job_role,
                    "description": d.description,
                    "min_cgpa": d.min_cgpa,
                    "eligible_branches": d.eligible_branches,
                    "approval_status": d.approval_status,
                    "application_deadline": d.application_deadline.isoformat(),
                }
                for d in items
            ]
        }
    )


@bp.post("/drives/<int:drive_id>/decision")
@admin_required
def decide_drive(drive_id: int):
    body = request.get_json(silent=True) or {}
    action = body.get("action")
    notes = body.get("notes")
    if action not in ("approve", "reject"):
        return err("VALIDATION_ERROR", "action must be 'approve' or 'reject'.", 422)

    from flask import g

    drive = PlacementDrive.query.get_or_404(drive_id)
    drive.approval_status = "approved" if action == "approve" else "rejected"
    drive.admin_notes = notes
    drive.approved_by_admin_id = g.admin.id
    drive.approved_at = datetime.utcnow()
    db.session.commit()
    cache_del(STATS_CACHE_KEY)
    cache_del_pattern("student:drives:v1*")
    return ok({"drive_id": drive.id, "approval_status": drive.approval_status})


@bp.get("/students")
@admin_required
def list_students():
    search = (request.args.get("search") or "").strip()
    branch = (request.args.get("branch") or "").strip()
    q = Student.query.join(User, Student.user_id == User.id)
    if search:
        like = f"%{search}%"
        q = q.filter(
            or_(
                Student.full_name.ilike(like),
                Student.roll_number.ilike(like),
                User.username.ilike(like),
                User.email.ilike(like),
            )
        )
    if branch:
        q = q.filter(Student.branch == branch)
    items = q.order_by(Student.created_at.desc()).limit(300).all()
    return ok(
        {
            "items": [
                {
                    "id": s.id,
                    "user_id": s.user_id,
                    "full_name": s.full_name,
                    "email": s.user.email,
                    "username": s.user.username,
                    "roll_number": s.roll_number,
                    "branch": s.branch,
                    "cgpa": s.cgpa,
                    "graduation_year": s.graduation_year,
                    "is_blacklisted": bool(s.is_blacklisted),
                    "account_status": s.user.status,
                    "created_at": s.created_at.isoformat(),
                }
                for s in items
            ]
        }
    )


@bp.post("/students/<int:student_id>/toggle-active")
@admin_required
def toggle_student_active(student_id: int):
    student = Student.query.get_or_404(student_id)
    user = student.user
    user.status = "disabled" if user.status == "active" else "active"
    db.session.commit()
    cache_del(STATS_CACHE_KEY)
    return ok({"student_id": student.id, "account_status": user.status})


@bp.get("/applications")
@admin_required
def list_applications():
    limit = min(int(request.args.get("limit", "50")), 200)
    status = request.args.get("status", "all")
    q = (
        Application.query.join(Student, Application.student_id == Student.id)
        .join(User, Student.user_id == User.id)
        .join(PlacementDrive, Application.drive_id == PlacementDrive.id)
        .join(Company, PlacementDrive.company_id == Company.id)
    )
    if status != "all":
        q = q.filter(Application.status == status)
    rows = q.order_by(Application.applied_at.desc()).limit(limit).all()
    return ok(
        {
            "items": [
                {
                    "id": a.id,
                    "status": a.status,
                    "applied_at": a.applied_at.isoformat(),
                    "student_name": a.student.full_name,
                    "student_email": a.student.user.email,
                    "drive_title": a.placement_drive.title,
                    "company_name": a.placement_drive.company.name,
                }
                for a in rows
            ]
        }
    )

