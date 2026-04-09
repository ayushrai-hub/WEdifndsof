from __future__ import annotations

from flask import Blueprint, current_app, request

from ..http import err, ok
from ..models import Admin
from ..security import issue_token, verify_password

bp = Blueprint("admin_auth", __name__, url_prefix="/api/admin/auth")


@bp.post("/login")
def login():
    body = request.get_json(silent=True) or {}
    username = body.get("username")
    password = body.get("password")
    if not username or not password:
        return err("VALIDATION_ERROR", "Username and password are required.", 422)

    admin = Admin.query.filter_by(username=username).first()
    if not admin or not verify_password(admin.password_hash, password):
        return err("INVALID_CREDENTIALS", "Invalid username or password.", 401)

    token = issue_token(
        subject=f"admin:{admin.id}",
        role=None,
        secret=current_app.config["ADMIN_JWT_SECRET"],
        issuer=current_app.config["JWT_ISSUER"],
        ttl_seconds=current_app.config["JWT_ACCESS_TTL_SECONDS"],
    )
    return ok({"admin": {"id": admin.id, "username": admin.username}, "token": token})

