from flask import Blueprint, g

from ..authz import user_required
from ..http import ok

bp = Blueprint("me", __name__, url_prefix="/api")


@bp.get("/me")
@user_required()
def me():
    return ok({"user": {"id": g.user.id, "username": g.user.username, "role": g.user.role, "status": g.user.status}})

