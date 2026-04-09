from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate

from .config import Settings
from .db import db

migrate = Migrate()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Settings())

    # CORS for local Vue dev server; tighten in production via env allowlist.
    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    db.init_app(app)
    migrate.init_app(app, db)

    # Blueprints
    from .routes.health import bp as health_bp
    from .routes.admin_auth import bp as admin_auth_bp
    from .routes.admin import bp as admin_bp
    from .routes.auth import bp as auth_bp
    from .routes.me import bp as me_bp
    from .routes.company_drives import bp as company_drives_bp
    from .routes.public_drives import bp as public_drives_bp
    from .routes.applications import bp as applications_bp
    from .routes.student_profile import bp as student_profile_bp

    app.register_blueprint(health_bp)
    app.register_blueprint(admin_auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(me_bp)
    app.register_blueprint(company_drives_bp)
    app.register_blueprint(public_drives_bp)
    app.register_blueprint(applications_bp)
    app.register_blueprint(student_profile_bp)

    # SQLite bootstrap for local/prototype runs. We will introduce migrations,
    # but we don't want first run to depend on them.
    with app.app_context():
        db.create_all()

    return app

