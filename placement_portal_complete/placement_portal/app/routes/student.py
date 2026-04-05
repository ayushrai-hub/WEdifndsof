from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import current_user
from app.models import db, Student, PlacementDrive, Application, ApprovalStatus, ApplicationStatus
from app.forms import StudentProfileForm
from app.utils.decorators import student_required
from app.utils.helpers import save_resume, delete_resume
from datetime import datetime

student_bp = Blueprint('student', __name__, url_prefix='/student')

@student_bp.route('/dashboard')
@student_required
def dashboard():
    """Student dashboard with overview."""
    # Count applications by status
    applications = Application.query.filter_by(student_id=current_user.id).all()

    stats = {
        'total_applications': len(applications),
        'pending': sum(1 for a in applications if a.status == ApplicationStatus.PENDING),
        'shortlisted': sum(1 for a in applications if a.status == ApplicationStatus.SHORTLISTED),
        'selected': sum(1 for a in applications if a.status == ApplicationStatus.SELECTED),
        'rejected': sum(1 for a in applications if a.status == ApplicationStatus.REJECTED)
    }

    # Recent applications
    recent_applications = Application.query.filter_by(student_id=current_user.id)        .order_by(Application.applied_at.desc()).limit(5).all()

    # Available drives (approved and deadline not passed)
    available_drives = PlacementDrive.query.filter_by(
        approval_status=ApprovalStatus.APPROVED
    ).filter(
        PlacementDrive.application_deadline > datetime.utcnow()
    ).order_by(PlacementDrive.application_deadline.asc()).limit(5).all()

    return render_template('student/dashboard.html', 
                         stats=stats,
                         recent_applications=recent_applications,
                         available_drives=available_drives)

@student_bp.route('/profile', methods=['GET', 'POST'])
@student_required
def profile():
    """View and edit student profile."""
    form = StudentProfileForm(obj=current_user)

    if form.validate_on_submit():
        current_user.full_name = form.full_name.data
        current_user.cgpa = form.cgpa.data
        current_user.phone = form.phone.data

        # Handle resume upload
        if form.resume.data:
            # Delete old resume if exists
            if current_user.resume_path:
                delete_resume(current_user.resume_path)

            # Save new resume
            filename = save_resume(form.resume.data, current_user.username)
            if filename:
                current_user.resume_path = filename

        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('student.profile'))

    return render_template('student/profile.html', form=form)

@student_bp.route('/drives')
@student_required
def drives():
    """View all available placement drives."""
    page = request.args.get('page', 1, type=int)

    # Only show approved drives with future deadlines
    drives = PlacementDrive.query.filter_by(
        approval_status=ApprovalStatus.APPROVED
    ).filter(
        PlacementDrive.application_deadline > datetime.utcnow()
    ).order_by(PlacementDrive.application_deadline.asc()).paginate(
        page=page, per_page=10, error_out=False
    )

    # Get IDs of drives student has already applied to
    applied_drive_ids = {
        app.drive_id for app in Application.query.filter_by(student_id=current_user.id).all()
    }

    return render_template('student/drives.html', 
                         drives=drives, 
                         applied_drive_ids=applied_drive_ids)

@student_bp.route('/drive/<int:drive_id>')
@student_required
def drive_detail(drive_id):
    """View details of a specific drive."""
    drive = PlacementDrive.query.filter_by(
        id=drive_id,
        approval_status=ApprovalStatus.APPROVED
    ).first_or_404()

    # Check if student has already applied
    existing_application = Application.query.filter_by(
        student_id=current_user.id,
        drive_id=drive_id
    ).first()

    # Check eligibility
    is_eligible = current_user.cgpa >= drive.min_cgpa

    return render_template('student/drive_detail.html', 
                         drive=drive,
                         existing_application=existing_application,
                         is_eligible=is_eligible)

@student_bp.route('/drive/<int:drive_id>/apply', methods=['POST'])
@student_required
def apply_drive(drive_id):
    """Apply to a placement drive."""
    drive = PlacementDrive.query.filter_by(
        id=drive_id,
        approval_status=ApprovalStatus.APPROVED
    ).first_or_404()

    # Check if already applied
    existing = Application.query.filter_by(
        student_id=current_user.id,
        drive_id=drive_id
    ).first()

    if existing:
        flash('You have already applied to this drive.', 'warning')
        return redirect(url_for('student.drive_detail', drive_id=drive_id))

    # Check eligibility
    if current_user.cgpa < drive.min_cgpa:
        flash('You do not meet the minimum CGPA requirement for this drive.', 'danger')
        return redirect(url_for('student.drive_detail', drive_id=drive_id))

    # Check deadline
    if datetime.utcnow() > drive.application_deadline:
        flash('The application deadline has passed.', 'danger')
        return redirect(url_for('student.drive_detail', drive_id=drive_id))

    # Create application
    application = Application(
        student_id=current_user.id,
        drive_id=drive_id,
        status=ApplicationStatus.PENDING
    )

    db.session.add(application)
    db.session.commit()

    flash('Application submitted successfully!', 'success')
    return redirect(url_for('student.my_applications'))

@student_bp.route('/applications')
@student_required
def my_applications():
    """View all my applications."""
    status_filter = request.args.get('status', 'all')

    query = Application.query.filter_by(student_id=current_user.id)

    if status_filter != 'all':
        query = query.filter_by(status=ApplicationStatus(status_filter))

    applications = query.order_by(Application.applied_at.desc()).all()

    return render_template('student/applications.html', 
                         applications=applications,
                         status_filter=status_filter)

@student_bp.route('/application/<int:application_id>')
@student_required
def application_detail(application_id):
    """View application details."""
    application = Application.query.filter_by(
        id=application_id,
        student_id=current_user.id
    ).first_or_404()

    return render_template('student/application_detail.html', application=application)
