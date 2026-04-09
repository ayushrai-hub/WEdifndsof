from __future__ import annotations

from datetime import datetime

from flask import Blueprint, g, request

from ..authz import user_required
from ..db import db
from ..eligibility import evaluate_student_drive_eligibility
from ..http import err, ok
from ..models import Application, PlacementDrive

bp = Blueprint("applications", __name__, url_prefix="/api")


ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "pending": {"shortlisted", "rejected"},
    "shortlisted": {"selected", "rejected"},
    "selected": set(),
    "rejected": set(),
}


@bp.post("/drives/<int:drive_id>/apply")
@user_required(roles={"student"})
def apply_to_drive(drive_id: int):
    student = g.user.student
    if not student:
        return err("FORBIDDEN", "Student profile required.", 403)
    if student.is_blacklisted:
        return err("STUDENT_BLACKLISTED", "Student is blacklisted.", 403)

    drive = PlacementDrive.query.filter_by(id=drive_id, approval_status="approved").first()
    if not drive:
        return err("NOT_FOUND", "Drive not found.", 404)

    elig = evaluate_student_drive_eligibility(student, drive)
    if not elig["eligible"]:
        return err(
            "NOT_ELIGIBLE",
            "You are not eligible for this drive.",
            400,
            {"reasons": elig["reasons"], "details": elig},
        )

    existing = Application.query.filter_by(student_id=student.id, drive_id=drive.id).first()
    if existing:
        return err("ALREADY_APPLIED", "You have already applied to this drive.", 409)

    app = Application(student_id=student.id, drive_id=drive.id, status="pending")
    db.session.add(app)
    db.session.commit()
    return ok({"application_id": app.id, "status": app.status}, 201)


@bp.get("/student/applications")
@user_required(roles={"student"})
def list_my_applications():
    student = g.user.student
    if not student:
        return err("FORBIDDEN", "Student profile required.", 403)

    status = request.args.get("status", "all")
    q = Application.query.filter_by(student_id=student.id)
    if status != "all":
        q = q.filter_by(status=status)

    items = q.order_by(Application.applied_at.desc()).limit(200).all()
    return ok(
        {
            "items": [
                {
                    "id": a.id,
                    "drive_id": a.drive_id,
                    "status": a.status,
                    "company_notes": a.company_notes,
                    "applied_at": a.applied_at.isoformat(),
                    "drive_title": a.placement_drive.title if a.placement_drive else None,
                    "job_role": a.placement_drive.job_role if a.placement_drive else None,
                    "company_name": a.placement_drive.company.name if a.placement_drive and a.placement_drive.company else None,
                }
                for a in items
            ]
        }
    )


@bp.get("/company/drives/<int:drive_id>/applicants")
@user_required(roles={"company"})
def list_drive_applicants(drive_id: int):
    company = g.user.company
    if not company:
        return err("FORBIDDEN", "Company profile required.", 403)
    if company.approval_status != "approved":
        return err("COMPANY_NOT_APPROVED", "Company not approved yet.", 403, {"approval_status": company.approval_status})

    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first()
    if not drive:
        return err("NOT_FOUND", "Drive not found.", 404)

    status = request.args.get("status", "all")
    q = Application.query.filter_by(drive_id=drive.id)
    if status != "all":
        q = q.filter_by(status=status)

    items = q.order_by(Application.applied_at.desc()).limit(500).all()
    return ok(
        {
            "items": [
                {
                    "id": a.id,
                    "student_id": a.student_id,
                    "status": a.status,
                    "company_notes": a.company_notes,
                    "applied_at": a.applied_at.isoformat(),
                    "resume_path": a.student.resume_path if a.student else None,
                    "student": {
                        "full_name": a.student.full_name,
                        "branch": a.student.branch,
                        "cgpa": a.student.cgpa,
                        "roll_number": a.student.roll_number,
                    }
                    if a.student
                    else None,
                }
                for a in items
            ]
        }
    )


@bp.post("/company/applications/<int:application_id>/status")
@user_required(roles={"company"})
def update_application_status(application_id: int):
    company = g.user.company
    if not company:
        return err("FORBIDDEN", "Company profile required.", 403)
    if company.approval_status != "approved":
        return err("COMPANY_NOT_APPROVED", "Company not approved yet.", 403, {"approval_status": company.approval_status})

    body = request.get_json(silent=True) or {}
    new_status = body.get("status")
    notes = body.get("notes")
    if new_status not in ALLOWED_TRANSITIONS:
        return err("VALIDATION_ERROR", "Invalid status.", 422)

    app = Application.query.get(application_id)
    if not app:
        return err("NOT_FOUND", "Application not found.", 404)

    drive = PlacementDrive.query.filter_by(id=app.drive_id, company_id=company.id).first()
    if not drive:
        return err("FORBIDDEN", "Not allowed for this application.", 403)

    allowed = ALLOWED_TRANSITIONS.get(app.status, set())
    if new_status not in allowed:
        return err(
            "INVALID_STATE_TRANSITION",
            "Invalid status transition.",
            409,
            {"from": app.status, "to": new_status, "allowed": sorted(list(allowed))},
        )

    app.status = new_status
    app.company_notes = notes
    app.updated_at = datetime.utcnow()
    db.session.commit()
    return ok({"application_id": app.id, "status": app.status})

