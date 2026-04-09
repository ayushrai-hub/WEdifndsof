from __future__ import annotations

from flask import jsonify


def ok(data, status=200):
    return jsonify({"ok": True, "data": data}), status


def err(code: str, message: str, status=400, details=None):
    payload = {"ok": False, "error": {"code": code, "message": message}}
    if details is not None:
        payload["error"]["details"] = details
    return jsonify(payload), status

