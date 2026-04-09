from __future__ import annotations

from flask import Blueprint, current_app, request

from ..db import db
from ..http import err, ok
from ..models import Company, Student, User
from ..security import hash_password, issue_token, verify_password

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@bp.post("/register/student")
def register_student():
    body = request.get_json(silent=True) or {}

    required = ["username", "email", "password", "full_name", "roll_number", "cgpa", "branch", "graduation_year"]
    missing = [k for k in required if body.get(k) in (None, "")]
    if missing:
        return err("VALIDATION_ERROR", "Missing required fields.", 422, {"missing": missing})

    if User.query.filter_by(username=body["username"]).first():
        return err("USERNAME_TAKEN", "Username already exists.", 409)
    if User.query.filter_by(email=body["email"]).first():
        return err("EMAIL_TAKEN", "Email already exists.", 409)
    if Student.query.filter_by(roll_number=body["roll_number"]).first():
        return err("ROLL_NUMBER_TAKEN", "Roll number already exists.", 409)

    user = User(
        username=body["username"],
        email=body["email"],
        password_hash=hash_password(body["password"]),
        role="student",
        status="active",
    )
    student = Student(
        user=user,
        full_name=body["full_name"],
        roll_number=body["roll_number"],
        cgpa=float(body["cgpa"]),
        branch=body["branch"],
        graduation_year=int(body["graduation_year"]),
        phone=body.get("phone"),
    )
    db.session.add_all([user, student])
    db.session.commit()

    return ok({"user_id": user.id, "role": "student"}, 201)


@bp.post("/register/company")
def register_company():
    body = request.get_json(silent=True) or {}

    required = ["username", "email", "password", "name"]
    missing = [k for k in required if body.get(k) in (None, "")]
    if missing:
        return err("VALIDATION_ERROR", "Missing required fields.", 422, {"missing": missing})

    if User.query.filter_by(username=body["username"]).first():
        return err("USERNAME_TAKEN", "Username already exists.", 409)
    if User.query.filter_by(email=body["email"]).first():
        return err("EMAIL_TAKEN", "Email already exists.", 409)
    if Company.query.filter_by(name=body["name"]).first():
        return err("COMPANY_NAME_TAKEN", "Company name already exists.", 409)

    user = User(
        username=body["username"],
        email=body["email"],
        password_hash=hash_password(body["password"]),
        role="company",
        status="active",
    )
    company = Company(
        user=user,
        name=body["name"],
        description=body.get("description"),
        website=body.get("website"),
        industry=body.get("industry"),
        location=body.get("location"),
        approval_status="pending",
    )
    db.session.add_all([user, company])
    db.session.commit()

    return ok({"user_id": user.id, "role": "company", "approval_status": company.approval_status}, 201)


@bp.post("/login")
def login():
    body = request.get_json(silent=True) or {}
    username = body.get("username")
    password = body.get("password")
    if not username or not password:
        return err("VALIDATION_ERROR", "Username and password are required.", 422)

    user = User.query.filter_by(username=username).first()
    if not user or not verify_password(user.password_hash, password):
        return err("INVALID_CREDENTIALS", "Invalid username or password.", 401)

    if user.status != "active":
        return err("ACCOUNT_DISABLED", "Account disabled.", 403)

    # Role-specific gates
    if user.role == "company":
        if not user.company:
            return err("INTERNAL_ERROR", "Company profile missing.", 500)
        if user.company.approval_status != "approved":
            return err("COMPANY_NOT_APPROVED", "Company not approved yet.", 403, {"approval_status": user.company.approval_status})

    if user.role == "student":
        if not user.student:
            return err("INTERNAL_ERROR", "Student profile missing.", 500)
        if user.student.is_blacklisted:
            return err("STUDENT_BLACKLISTED", "Student is blacklisted.", 403)

    token = issue_token(
        subject=f"user:{user.id}",
        role=user.role,
        secret=current_app.config["USER_JWT_SECRET"],
        issuer=current_app.config["JWT_ISSUER"],
        ttl_seconds=current_app.config["JWT_ACCESS_TTL_SECONDS"],
    )

    return ok(
        {
            "token": token,
            "user": {"id": user.id, "username": user.username, "role": user.role, "status": user.status},
        }
    )

