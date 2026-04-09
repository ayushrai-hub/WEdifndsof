from __future__ import annotations

from datetime import datetime

from flask import Blueprint, g, request

from ..authz import user_required
from ..eligibility import evaluate_student_drive_eligibility
from ..cache import cache_get_json, cache_set_json
from ..http import ok
from ..models import PlacementDrive

bp = Blueprint("public_drives", __name__, url_prefix="/api")

CACHE_TTL_SECONDS = 30


@bp.get("/drives")
@user_required(roles={"student"})
def list_drives():
    search = request.args.get("search", "")
    cache_key = "student:drives:v1" if not search else f"student:drives:v1:search={search}"
    cached = cache_get_json(cache_key)
    if cached is not None:
        return ok(cached)

    q = PlacementDrive.query.filter_by(approval_status="approved")
    q = q.filter(PlacementDrive.application_deadline > datetime.utcnow())
    if search:
        q = q.filter(PlacementDrive.title.contains(search))

    items = q.order_by(PlacementDrive.application_deadline.asc()).limit(200).all()
    data = {
        "items": [
            {
                "id": d.id,
                "company_id": d.company_id,
                "company_name": d.company.name if d.company else "",
                "title": d.title,
                "description": (d.description[:240] + "…") if d.description and len(d.description) > 240 else d.description,
                "job_role": d.job_role,
                "salary_package": d.salary_package,
                "location": d.location,
                "min_cgpa": d.min_cgpa,
                "eligible_branches": d.eligible_branches,
                "application_deadline": d.application_deadline.isoformat(),
            }
            for d in items
        ]
    }
    cache_set_json(cache_key, data, CACHE_TTL_SECONDS)
    return ok(data)


@bp.get("/drives/<int:drive_id>")
@user_required(roles={"student"})
def drive_detail(drive_id: int):
    d = PlacementDrive.query.filter_by(id=drive_id, approval_status="approved").first_or_404()
    student = g.user.student
    elig = (
        evaluate_student_drive_eligibility(student, d)
        if student
        else {"eligible": False, "reasons": ["not_a_student"], "min_cgpa": d.min_cgpa, "eligible_branches": None}
    )
    return ok(
        {
            "id": d.id,
            "company_id": d.company_id,
            "company_name": d.company.name if d.company else "",
            "title": d.title,
            "description": d.description,
            "job_role": d.job_role,
            "salary_package": d.salary_package,
            "location": d.location,
            "min_cgpa": d.min_cgpa,
            "eligible_branches": d.eligible_branches,
            "application_deadline": d.application_deadline.isoformat(),
            "drive_date": d.drive_date.isoformat() if d.drive_date else None,
            "is_eligible": elig["eligible"],
            "eligibility": elig,
        }
    )

