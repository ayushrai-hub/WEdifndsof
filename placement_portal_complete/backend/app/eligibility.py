from __future__ import annotations

from datetime import datetime
from typing import Any

from .models import PlacementDrive, Student


def _parse_branches(raw: str | None) -> set[str]:
    if not raw:
        return set()
    return {b.strip().upper() for b in raw.split(",") if b.strip()}


def evaluate_student_drive_eligibility(student: Student, drive: PlacementDrive) -> dict[str, Any]:
    reasons: list[str] = []
    if student.is_blacklisted:
        reasons.append("blacklisted")
    if datetime.utcnow() > drive.application_deadline:
        reasons.append("deadline_passed")
    branches = _parse_branches(drive.eligible_branches)
    if branches and student.branch.upper() not in branches:
        reasons.append("branch_not_eligible")
    if float(student.cgpa) < float(drive.min_cgpa):
        reasons.append("cgpa_below_minimum")
    eligible = len(reasons) == 0
    return {
        "eligible": eligible,
        "reasons": reasons,
        "min_cgpa": drive.min_cgpa,
        "eligible_branches": sorted(branches) if branches else None,
    }
