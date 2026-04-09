from __future__ import annotations

from datetime import datetime

from flask import Blueprint, g, request

from ..authz import user_required
from ..cache import cache_del_pattern
from ..db import db
from ..http import err, ok
from ..models import Application, PlacementDrive

bp = Blueprint("company_drives", __name__, url_prefix="/api/company")


def _company_id_or_forbidden():
    company = getattr(g.user, "company", None)
    if not company:
        return None, err("FORBIDDEN", "Company profile required.", 403)
    if company.approval_status != "approved":
        return None, err("COMPANY_NOT_APPROVED", "Company not approved yet.", 403, {"approval_status": company.approval_status})
    return company.id, None


@bp.get("/me")
@user_required(roles={"company"})
def company_me():
    company = g.user.company
    if not company:
        return err("FORBIDDEN", "Company profile required.", 403)
    return ok(
        {
            "name": company.name,
            "approval_status": company.approval_status,
            "description": company.description,
            "website": company.website,
            "industry": company.industry,
            "location": company.location,
        }
    )


@bp.get("/stats")
@user_required(roles={"company"})
def dashboard_stats():
    company_id, error = _company_id_or_forbidden()
    if error:
        return error

    company = g.user.company
    total_drives = PlacementDrive.query.filter_by(company_id=company_id).count()
    pending_drives = PlacementDrive.query.filter_by(company_id=company_id, approval_status="pending").count()
    approved_drives = PlacementDrive.query.filter_by(company_id=company_id, approval_status="approved").count()
    total_applications = (
        Application.query.join(PlacementDrive).filter(PlacementDrive.company_id == company_id).count()
    )

    return ok(
        {
            "company_name": company.name,
            "total_drives": total_drives,
            "pending_drives": pending_drives,
            "approved_drives": approved_drives,
            "total_applications": total_applications,
        }
    )


@bp.get("/drives")
@user_required(roles={"company"})
def list_drives():
    company_id, error = _company_id_or_forbidden()
    if error:
        return error

    status = request.args.get("status", "all")
    q = PlacementDrive.query.filter_by(company_id=company_id)
    if status != "all":
        q = q.filter_by(approval_status=status)

    items = q.order_by(PlacementDrive.created_at.desc()).limit(200).all()
    return ok(
        {
            "items": [
                {
                    "id": d.id,
                    "title": d.title,
                    "job_role": d.job_role,
                    "salary_package": d.salary_package,
                    "location": d.location,
                    "min_cgpa": d.min_cgpa,
                    "approval_status": d.approval_status,
                    "application_deadline": d.application_deadline.isoformat(),
                    "created_at": d.created_at.isoformat(),
                }
                for d in items
            ]
        }
    )


@bp.post("/drives")
@user_required(roles={"company"})
def create_drive():
    company_id, error = _company_id_or_forbidden()
    if error:
        return error

    body = request.get_json(silent=True) or {}
    required = ["title", "description", "job_role", "salary_package", "application_deadline"]
    missing = [k for k in required if body.get(k) in (None, "")]
    if missing:
        return err("VALIDATION_ERROR", "Missing required fields.", 422, {"missing": missing})

    try:
        application_deadline = datetime.fromisoformat(body["application_deadline"].replace("Z", "+00:00"))
    except Exception:
        return err("VALIDATION_ERROR", "application_deadline must be ISO-8601 datetime.", 422)

    if application_deadline <= datetime.utcnow().replace(tzinfo=application_deadline.tzinfo):
        return err("VALIDATION_ERROR", "application_deadline must be in the future.", 422)

    drive_date = None
    if body.get("drive_date"):
        try:
            drive_date = datetime.fromisoformat(body["drive_date"].replace("Z", "+00:00"))
        except Exception:
            return err("VALIDATION_ERROR", "drive_date must be ISO-8601 datetime.", 422)

    eligible_branches = body.get("eligible_branches")
    if isinstance(eligible_branches, list):
        eligible_branches = ",".join([str(x) for x in eligible_branches])

    d = PlacementDrive(
        company_id=company_id,
        title=body["title"],
        description=body["description"],
        job_role=body["job_role"],
        salary_package=body["salary_package"],
        location=body.get("location"),
        min_cgpa=float(body.get("min_cgpa", 0.0) or 0.0),
        eligible_branches=eligible_branches,
        application_deadline=application_deadline,
        drive_date=drive_date,
        approval_status="pending",
    )
    db.session.add(d)
    db.session.commit()
    cache_del_pattern("student:drives:v1*")
    return ok({"id": d.id, "approval_status": d.approval_status}, 201)


@bp.patch("/drives/<int:drive_id>")
@user_required(roles={"company"})
def update_drive(drive_id: int):
    company_id, error = _company_id_or_forbidden()
    if error:
        return error

    d = PlacementDrive.query.filter_by(id=drive_id, company_id=company_id).first()
    if not d:
        return err("NOT_FOUND", "Drive not found.", 404)

    body = request.get_json(silent=True) or {}
    for field in ["title", "description", "job_role", "salary_package", "location", "eligible_branches"]:
        if field in body:
            setattr(d, field, body[field])

    if "min_cgpa" in body and body["min_cgpa"] is not None:
        d.min_cgpa = float(body["min_cgpa"])

    if "application_deadline" in body and body["application_deadline"]:
        try:
            d.application_deadline = datetime.fromisoformat(body["application_deadline"].replace("Z", "+00:00"))
        except Exception:
            return err("VALIDATION_ERROR", "application_deadline must be ISO-8601 datetime.", 422)

    # Any edit returns drive to pending review
    d.approval_status = "pending"
    db.session.commit()
    cache_del_pattern("student:drives:v1*")
    return ok({"id": d.id, "approval_status": d.approval_status})


@bp.delete("/drives/<int:drive_id>")
@user_required(roles={"company"})
def delete_drive(drive_id: int):
    company_id, error = _company_id_or_forbidden()
    if error:
        return error

    d = PlacementDrive.query.filter_by(id=drive_id, company_id=company_id).first()
    if not d:
        return err("NOT_FOUND", "Drive not found.", 404)

    db.session.delete(d)
    db.session.commit()
    cache_del_pattern("student:drives:v1*")
    return ok({"deleted": True})

