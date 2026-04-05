from flask import Blueprint, render_template, redirect, url_for, flash, request
from sqlalchemy import func
from app.models import db, Admin, Student, Company, PlacementDrive, Application, ApprovalStatus
from app.forms import ApprovalForm
from app.utils.decorators import admin_required

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    """Admin dashboard with statistics."""
    stats = {
        'total_students': Student.query.count(),
        'total_companies': Company.query.count(),
        'approved_companies': Company.query.filter_by(approval_status=ApprovalStatus.APPROVED).count(),
        'pending_companies': Company.query.filter_by(approval_status=ApprovalStatus.PENDING).count(),
        'total_drives': PlacementDrive.query.count(),
        'approved_drives': PlacementDrive.query.filter_by(approval_status=ApprovalStatus.APPROVED).count(),
        'pending_drives': PlacementDrive.query.filter_by(approval_status=ApprovalStatus.PENDING).count(),
        'total_applications': Application.query.count(),
        'shortlisted_applications': Application.query.filter_by(status='shortlisted').count(),
        'selected_applications': Application.query.filter_by(status='selected').count(),
        'blacklisted_students': Student.query.filter_by(is_blacklisted=True).count()
    }

    # Recent activity
    recent_companies = Company.query.order_by(Company.created_at.desc()).limit(5).all()
    recent_drives = PlacementDrive.query.order_by(PlacementDrive.created_at.desc()).limit(5).all()
    recent_applications = Application.query.order_by(Application.applied_at.desc()).limit(5).all()

    return render_template('admin/dashboard.html', 
                         stats=stats, 
                         recent_companies=recent_companies,
                         recent_drives=recent_drives,
                         recent_applications=recent_applications)

@admin_bp.route('/students')
@admin_required
def students():
    """List all students with search functionality."""
    search = request.args.get('search', '')
    page = request.args.get('page', 1, type=int)

    query = Student.query
    if search:
        query = query.filter(
            db.or_(
                Student.username.contains(search),
                Student.email.contains(search),
                Student.full_name.contains(search),
                Student.roll_number.contains(search)
            )
        )

    students = query.order_by(Student.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )

    return render_template('admin/students.html', students=students, search=search)

@admin_bp.route('/student/<int:student_id>/toggle-blacklist', methods=['POST'])
@admin_required
def toggle_blacklist(student_id):
    """Toggle student blacklist status."""
    student = Student.query.get_or_404(student_id)
    student.is_blacklisted = not student.is_blacklisted
    db.session.commit()

    action = 'blacklisted' if student.is_blacklisted else 'removed from blacklist'
    flash(f'Student {student.username} has been {action}.', 'success')
    return redirect(url_for('admin.students'))

@admin_bp.route('/companies')
@admin_required
def companies():
    """List all companies with filter functionality."""
    status_filter = request.args.get('status', 'all')
    search = request.args.get('search', '')
    page = request.args.get('page', 1, type=int)

    query = Company.query

    if status_filter != 'all':
        query = query.filter_by(approval_status=ApprovalStatus(status_filter))

    if search:
        query = query.filter(
            db.or_(
                Company.username.contains(search),
                Company.email.contains(search),
                Company.name.contains(search)
            )
        )

    companies = query.order_by(Company.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )

    return render_template('admin/companies.html', 
                         companies=companies, 
                         status_filter=status_filter,
                         search=search)

@admin_bp.route('/company/<int:company_id>/approve', methods=['GET', 'POST'])
@admin_required
def approve_company(company_id):
    """Approve or reject a company."""
    company = Company.query.get_or_404(company_id)
    form = ApprovalForm()

    if form.validate_on_submit():
        action = form.action.data
        if action == 'approve':
            company.approval_status = ApprovalStatus.APPROVED
            flash(f'Company {company.name} has been approved.', 'success')
        else:
            company.approval_status = ApprovalStatus.REJECTED
            flash(f'Company {company.name} has been rejected.', 'info')

        company.admin_notes = form.notes.data
        db.session.commit()
        return redirect(url_for('admin.companies'))

    return render_template('admin/approve_company.html', company=company, form=form)

@admin_bp.route('/drives')
@admin_required
def drives():
    """List all placement drives."""
    status_filter = request.args.get('status', 'all')
    page = request.args.get('page', 1, type=int)

    query = PlacementDrive.query

    if status_filter != 'all':
        query = query.filter_by(approval_status=ApprovalStatus(status_filter))

    drives = query.order_by(PlacementDrive.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )

    return render_template('admin/drives.html', 
                         drives=drives, 
                         status_filter=status_filter)

@admin_bp.route('/drive/<int:drive_id>/approve', methods=['GET', 'POST'])
@admin_required
def approve_drive(drive_id):
    """Approve or reject a placement drive."""
    drive = PlacementDrive.query.get_or_404(drive_id)
    form = ApprovalForm()

    if form.validate_on_submit():
        action = form.action.data
        if action == 'approve':
            drive.approval_status = ApprovalStatus.APPROVED
            drive.is_approved = True
            flash(f'Drive "{drive.title}" has been approved.', 'success')
        else:
            drive.approval_status = ApprovalStatus.REJECTED
            drive.is_approved = False
            flash(f'Drive "{drive.title}" has been rejected.', 'info')

        db.session.commit()
        return redirect(url_for('admin.drives'))

    return render_template('admin/approve_drive.html', drive=drive, form=form)

@admin_bp.route('/applications')
@admin_required
def applications():
    """View all applications."""
    page = request.args.get('page', 1, type=int)

    applications = Application.query.order_by(Application.applied_at.desc()).paginate(
        page=page, per_page=30, error_out=False
    )

    return render_template('admin/applications.html', applications=applications)
