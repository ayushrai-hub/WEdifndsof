"""Pytest fixtures: isolated SQLite file + Redis cache stubbed (no broker required)."""

from __future__ import annotations

import json

import pytest


@pytest.fixture
def client(monkeypatch, tmp_path):
    db_path = tmp_path / "test.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path}")
    monkeypatch.setenv("FLASK_SECRET_KEY", "test-flask-secret")
    monkeypatch.setenv("ADMIN_JWT_SECRET", "test-admin-jwt")
    monkeypatch.setenv("USER_JWT_SECRET", "test-user-jwt")
    monkeypatch.setenv("JWT_ISSUER", "pytest")
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))

    import app.cache as cache_mod

    monkeypatch.setattr(cache_mod, "cache_get_json", lambda key: None)
    monkeypatch.setattr(cache_mod, "cache_set_json", lambda key, value, ttl_seconds: None)
    monkeypatch.setattr(cache_mod, "cache_del", lambda *keys: None)
    monkeypatch.setattr(cache_mod, "cache_del_pattern", lambda match: 0)

    from app import create_app
    from app.db import db
    from app.models import Admin
    from app.security import hash_password

    application = create_app()
    with application.app_context():
        if not Admin.query.filter_by(username="admin").first():
            db.session.add(Admin(username="admin", password_hash=hash_password("admin123")))
            db.session.commit()

    return application.test_client()


@pytest.fixture
def api(client):
    class API:
        def post_json(self, path, body, auth=None):
            h = {"Content-Type": "application/json"}
            if auth:
                h["Authorization"] = f"Bearer {auth}"
            return client.post(path, data=json.dumps(body), headers=h)

        def get(self, path, auth=None):
            h = {}
            if auth:
                h["Authorization"] = f"Bearer {auth}"
            return client.get(path, headers=h)

    return API()
