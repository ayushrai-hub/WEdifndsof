#!/usr/bin/env bash
set -euo pipefail

python - <<'PY'
import os
from pathlib import Path

from app import create_app
from app.db import db
from app.models import Admin
from app.security import hash_password

app = create_app()

with app.app_context():
    Path(app.config["UPLOAD_DIR"]).mkdir(parents=True, exist_ok=True)
    db.create_all()
    username = os.environ.get("ADMIN_USERNAME", "admin")
    password = os.environ.get("ADMIN_PASSWORD", "admin123")
    if not Admin.query.filter_by(username=username).first():
        db.session.add(Admin(username=username, password_hash=hash_password(password)))
        db.session.commit()
        print(f"Seeded admin: {username}")
PY

exec flask --app wsgi run --host 0.0.0.0 --port 5000

