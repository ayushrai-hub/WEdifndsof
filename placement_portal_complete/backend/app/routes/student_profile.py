from __future__ import annotations

import csv
import os
import uuid
from collections import Counter
from datetime import datetime
from io import StringIO
from pathlib import Path

from flask import Blueprint, Response, current_app, g, request
from werkzeug.utils import secure_filename

from ..authz import user_required
from ..db import db
from ..http import err, ok
from ..models import Application, PlacementDrive

bp = Blueprint("student_profile", __name__, url_prefix="/api/student")

ALLOWED_RESUME_EXT = {"pdf", "doc", "docx"}


def _ensure_upload_dir() -> str:
    path = current_app.config["UPLOAD_DIR"]
    Path(path).mkdir(parents=True, exist_ok=True)
    return path


@bp.get("/profile")
@user_required(roles={"student"})
def get_profile():
    s = g.user.student
    if not s:
        return err("FORBIDDEN", "Student profile required.", 403)
    return ok(
        {
            "full_name": s.full_name,
            "roll_number": s.roll_number,
            "cgpa": s.cgpa,
            "branch": s.branch,
            "graduation_year": s.graduation_year,
            "phone": s.phone,
            "resume_path": s.resume_path,
        }
    )


@bp.get("/applications/export")
@user_required(roles={"student"})
def export_applications_csv():
    s = g.user.student
    if not s:
        return err("FORBIDDEN", "Student profile required.", 403)

    rows = (
        Application.query.filter_by(student_id=s.id)
        .order_by(Application.applied_at.desc())
        .all()
    )
    buf = StringIO()
    w = csv.writer(buf)
    w.writerow(["company", "drive_title", "job_role", "status", "applied_at"])
    for a in rows:
        d = a.placement_drive
        if not d:
            continue
        co = d.company
        w.writerow(
            [
                co.name if co else "",
                d.title,
                d.job_role,
                a.status,
                a.applied_at.isoformat(),
            ]
        )
    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": 'attachment; filename="my_applications.csv"'},
    )


@bp.get("/stats")
@user_required(roles={"student"})
def dashboard_stats():
    s = g.user.student
    if not s:
        return err("FORBIDDEN", "Student profile required.", 403)

    apps = Application.query.filter_by(student_id=s.id).all()
    by_status = dict(Counter(a.status for a in apps))
    open_drives = PlacementDrive.query.filter_by(approval_status="approved").filter(
        PlacementDrive.application_deadline > datetime.utcnow()
    ).count()

    return ok(
        {
            "full_name": s.full_name,
            "branch": s.branch,
            "cgpa": s.cgpa,
            "resume_uploaded": bool(s.resume_path),
            "applications_total": len(apps),
            "applications_by_status": by_status,
            "open_drives_count": open_drives,
            "is_blacklisted": bool(s.is_blacklisted),
        }
    )


@bp.patch("/profile")
@user_required(roles={"student"})
def patch_profile():
    s = g.user.student
    if not s:
        return err("FORBIDDEN", "Student profile required.", 403)
    body = request.get_json(silent=True) or {}
    if "full_name" in body and body["full_name"]:
        s.full_name = body["full_name"]
    if "cgpa" in body and body["cgpa"] is not None:
        s.cgpa = float(body["cgpa"])
    if "phone" in body:
        s.phone = body["phone"]
    db.session.commit()
    return ok({"updated": True})


@bp.post("/profile/resume")
@user_required(roles={"student"})
def upload_resume():
    s = g.user.student
    if not s:
        return err("FORBIDDEN", "Student profile required.", 403)
    if "resume" not in request.files:
        return err("VALIDATION_ERROR", "Missing resume file.", 422)
    f = request.files["resume"]
    if not f or not f.filename:
        return err("VALIDATION_ERROR", "Empty file.", 422)
    ext = f.filename.rsplit(".", 1)[-1].lower() if "." in f.filename else ""
    if ext not in ALLOWED_RESUME_EXT:
        return err("VALIDATION_ERROR", "Only pdf, doc, docx allowed.", 422)

    upload_dir = _ensure_upload_dir()
    safe = secure_filename(f.filename)
    unique = f"{uuid.uuid4().hex}_{g.user.username}_{safe}"
    path = os.path.join(upload_dir, unique)
    f.save(path)
    s.resume_path = unique
    db.session.commit()
    return ok({"resume_path": unique})
