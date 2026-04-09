import os

from app import create_app
from app.db import db
from app.models import Admin
from app.security import hash_password


app = create_app()


@app.cli.command("seed-admin")
def seed_admin():
    """Create admin user if not exists. Uses ADMIN_USERNAME/ADMIN_PASSWORD env vars."""
    username = os.environ.get("ADMIN_USERNAME", "admin")
    password = os.environ.get("ADMIN_PASSWORD", "admin123")

    with app.app_context():
        existing = Admin.query.filter_by(username=username).first()
        if existing:
            print("Admin already exists.")
            return

        admin = Admin(username=username, password_hash=hash_password(password))
        db.session.add(admin)
        db.session.commit()
        print(f"Seeded admin: {username}")

