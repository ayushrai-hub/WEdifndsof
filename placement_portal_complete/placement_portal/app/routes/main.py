from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Landing page."""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return render_template('index.html')

@main_bp.route('/dashboard')
def dashboard():
    """Redirect to role-specific dashboard."""
    if not current_user.is_authenticated:
        return redirect(url_for('auth.login'))

    from app.models import Admin, Student, Company

    if isinstance(current_user, Admin):
        return redirect(url_for('admin.dashboard'))
    elif isinstance(current_user, Company):
        return redirect(url_for('company.dashboard'))
    else:
        return redirect(url_for('student.dashboard'))
