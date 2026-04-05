from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.models import db, Admin, Student, Company, ApprovalStatus
from app.forms import LoginForm, StudentRegistrationForm, CompanyRegistrationForm

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Handle login for all user types."""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data

        # Try to find user in each table
        user = None
        user_type = None

        # Check Admin
        user = Admin.query.filter_by(username=username).first()
        if user:
            user_type = 'admin'

        # Check Student
        if not user:
            user = Student.query.filter_by(username=username).first()
            if user:
                user_type = 'student'

        # Check Company
        if not user:
            user = Company.query.filter_by(username=username).first()
            if user:
                user_type = 'company'

        if user and user.check_password(password):
            # Check approval status for companies
            if user_type == 'company':
                if user.approval_status == ApprovalStatus.REJECTED:
                    flash('Your company registration has been rejected. Contact admin for details.', 'danger')
                    return redirect(url_for('auth.login'))
                elif user.approval_status == ApprovalStatus.PENDING:
                    flash('Your company account is pending approval. Please wait for admin approval.', 'warning')
                    return redirect(url_for('auth.login'))

            # Check blacklist for students
            if user_type == 'student' and user.is_blacklisted:
                flash('Your account has been blacklisted. Contact admin for assistance.', 'danger')
                return redirect(url_for('auth.login'))

            login_user(user)
            flash(f'Welcome back, {username}!', 'success')

            # Redirect based on role
            if user_type == 'admin':
                return redirect(url_for('admin.dashboard'))
            elif user_type == 'company':
                return redirect(url_for('company.dashboard'))
            else:
                return redirect(url_for('student.dashboard'))
        else:
            flash('Invalid username or password.', 'danger')

    return render_template('auth/login.html', form=form)

@auth_bp.route('/register/student', methods=['GET', 'POST'])
def register_student():
    """Handle student registration."""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    form = StudentRegistrationForm()
    if form.validate_on_submit():
        # Check for existing username or email
        if Student.query.filter_by(username=form.username.data).first():
            flash('Username already exists. Please choose a different one.', 'danger')
            return render_template('auth/register_student.html', form=form)

        if Student.query.filter_by(email=form.email.data).first():
            flash('Email already registered. Please use a different email.', 'danger')
            return render_template('auth/register_student.html', form=form)

        if Student.query.filter_by(roll_number=form.roll_number.data).first():
            flash('Roll number already registered.', 'danger')
            return render_template('auth/register_student.html', form=form)

        # Create new student
        student = Student(
            username=form.username.data,
            email=form.email.data,
            full_name=form.full_name.data,
            roll_number=form.roll_number.data,
            cgpa=form.cgpa.data,
            branch=form.branch.data,
            graduation_year=form.graduation_year.data,
            phone=form.phone.data
        )
        student.set_password(form.password.data)

        db.session.add(student)
        db.session.commit()

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register_student.html', form=form)

@auth_bp.route('/register/company', methods=['GET', 'POST'])
def register_company():
    """Handle company registration."""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    form = CompanyRegistrationForm()
    if form.validate_on_submit():
        # Check for existing username or email
        if Company.query.filter_by(username=form.username.data).first():
            flash('Username already exists. Please choose a different one.', 'danger')
            return render_template('auth/register_company.html', form=form)

        if Company.query.filter_by(email=form.email.data).first():
            flash('Email already registered. Please use a different email.', 'danger')
            return render_template('auth/register_company.html', form=form)

        if Company.query.filter_by(name=form.name.data).first():
            flash('Company name already registered.', 'danger')
            return render_template('auth/register_company.html', form=form)

        # Create new company
        company = Company(
            username=form.username.data,
            email=form.email.data,
            name=form.name.data,
            description=form.description.data,
            website=form.website.data,
            industry=form.industry.data,
            location=form.location.data,
            approval_status=ApprovalStatus.PENDING
        )
        company.set_password(form.password.data)

        db.session.add(company)
        db.session.commit()

        flash('Registration successful! Your account is pending admin approval. You will be notified once approved.', 'info')
        return redirect(url_for('auth.login'))

    return render_template('auth/register_company.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    """Handle logout."""
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('main.index'))
