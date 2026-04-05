from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from app.config import Config

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    """Application factory pattern."""
    app = Flask(__name__, 
                template_folder='templates',
                static_folder='static')
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'

    # Register blueprints
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.admin import admin_bp
    from app.routes.company import company_bp
    from app.routes.student import student_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(company_bp)
    app.register_blueprint(student_bp)

    # Register template filters
    from app.utils.helpers import format_datetime, truncate_text
    app.jinja_env.filters['datetime'] = format_datetime
    app.jinja_env.filters['truncate'] = truncate_text

    # Create database tables and seed admin
    with app.app_context():
        db.create_all()
        seed_admin()

    return app

def seed_admin():
    """Seed the admin user if not exists."""
    from app.models import Admin
    from flask import current_app

    admin = Admin.query.filter_by(username=current_app.config['ADMIN_USERNAME']).first()
    if not admin:
        admin = Admin(username=current_app.config['ADMIN_USERNAME'])
        admin.set_password(current_app.config['ADMIN_PASSWORD'])
        db.session.add(admin)
        db.session.commit()
        print(f"Admin user created: {current_app.config['ADMIN_USERNAME']}")

@login_manager.user_loader
def load_user(user_id):
    """Load user based on ID and type."""
    from app.models import Admin, Student, Company

    # Try loading from each table
    # Format: "type:id" (e.g., "admin:1", "student:5")
    if ':' in user_id:
        user_type, id_str = user_id.split(':')
        user_id_int = int(id_str)

        if user_type == 'admin':
            return Admin.query.get(user_id_int)
        elif user_type == 'student':
            return Student.query.get(user_id_int)
        elif user_type == 'company':
            return Company.query.get(user_id_int)

    return None
