from __future__ import annotations

from functools import wraps
from typing import Callable, Optional

from flask import current_app, g, request

from .http import err
from .models import Admin, User
from .security import decode_token


def _get_bearer_token() -> Optional[str]:
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    return header.removeprefix("Bearer ").strip() or None


def admin_required(fn: Callable):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        token = _get_bearer_token()
        if not token:
            return err("UNAUTHORIZED", "Missing bearer token.", 401)

        try:
            claims = decode_token(
                token,
                secret=current_app.config["ADMIN_JWT_SECRET"],
                issuer=current_app.config["JWT_ISSUER"],
            )
        except Exception:
            return err("UNAUTHORIZED", "Invalid token.", 401)

        if not claims.sub.startswith("admin:"):
            return err("FORBIDDEN", "Admin token required.", 403)

        admin_id = int(claims.sub.split(":", 1)[1])
        admin = Admin.query.get(admin_id)
        if not admin:
            return err("UNAUTHORIZED", "Admin not found.", 401)

        g.admin = admin
        return fn(*args, **kwargs)

    return wrapper


def user_required(*, roles: Optional[set[str]] = None):
    def decorator(fn: Callable):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            token = _get_bearer_token()
            if not token:
                return err("UNAUTHORIZED", "Missing bearer token.", 401)

            try:
                claims = decode_token(
                    token,
                    secret=current_app.config["USER_JWT_SECRET"],
                    issuer=current_app.config["JWT_ISSUER"],
                )
            except Exception:
                return err("UNAUTHORIZED", "Invalid token.", 401)

            if not claims.sub.startswith("user:"):
                return err("FORBIDDEN", "User token required.", 403)

            user_id = int(claims.sub.split(":", 1)[1])
            user = User.query.get(user_id)
            if not user:
                return err("UNAUTHORIZED", "User not found.", 401)
            if user.status != "active":
                return err("ACCOUNT_DISABLED", "Account disabled.", 403)

            if roles and user.role not in roles:
                return err("FORBIDDEN", "Insufficient role.", 403)

            g.user = user
            return fn(*args, **kwargs)

        return wrapper

    return decorator

