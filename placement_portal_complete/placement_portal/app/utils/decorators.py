from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user

def admin_required(f):
    """Decorator to restrict access to admin users only."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))

        from app.models import Admin
        if not isinstance(current_user, Admin):
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

def company_required(f):
    """Decorator to restrict access to approved company users only."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))

        from app.models import Company, ApprovalStatus
        if not isinstance(current_user, Company):
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('main.index'))

        if current_user.approval_status != ApprovalStatus.APPROVED:
            flash('Your company account is pending approval. Please wait for admin approval.', 'warning')
            return redirect(url_for('company.pending_approval'))

        return f(*args, **kwargs)
    return decorated_function

def student_required(f):
    """Decorator to restrict access to student users only."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))

        from app.models import Student
        if not isinstance(current_user, Student):
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('main.index'))

        if current_user.is_blacklisted:
            flash('Your account has been blacklisted. Contact admin for assistance.', 'danger')
            return redirect(url_for('main.index'))

        return f(*args, **kwargs)
    return decorated_function

def role_required(allowed_roles):
    """Generic decorator to restrict access based on user roles."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('auth.login'))

            user_role = current_user.get_role().value
            if user_role not in allowed_roles:
                flash('You do not have permission to access this page.', 'danger')
                return redirect(url_for('main.index'))

            return f(*args, **kwargs)
        return decorated_function
    return decorator
