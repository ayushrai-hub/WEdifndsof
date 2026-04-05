from flask import Blueprint, render_template, redirect, url_for, flash, request
from app.models import db, Company, PlacementDrive, Application, ApprovalStatus, ApplicationStatus
from app.forms import PlacementDriveForm, ApplicationStatusForm
from app.utils.decorators import company_required
from datetime import datetime

company_bp = Blueprint('company', __name__, url_prefix='/company')

@company_bp.route('/pending-approval')
def pending_approval():
    """Show pending approval page for companies waiting for admin approval."""
    return render_template('company/pending_approval.html')

@company_bp.route('/dashboard')
@company_required
def dashboard():
    """Company dashboard with statistics."""
    company_id = current_user.id

    stats = {
        'total_drives': PlacementDrive.query.filter_by(company_id=company_id).count(),
        'active_drives': PlacementDrive.query.filter_by(
            company_id=company_id, 
            approval_status=ApprovalStatus.APPROVED
        ).filter(PlacementDrive.application_deadline > datetime.utcnow()).count(),
        'total_applications': Application.query.join(PlacementDrive).filter(
            PlacementDrive.company_id == company_id
        ).count(),
        'shortlisted': Application.query.join(PlacementDrive).filter(
            PlacementDrive.company_id == company_id,
            Application.status == ApplicationStatus.SHORTLISTED
        ).count(),
        'selected': Application.query.join(PlacementDrive).filter(
            PlacementDrive.company_id == company_id,
            Application.status == ApplicationStatus.SELECTED
        ).count()
    }

    # Recent drives
    recent_drives = PlacementDrive.query.filter_by(company_id=company_id)        .order_by(PlacementDrive.created_at.desc()).limit(5).all()

    return render_template('company/dashboard.html', stats=stats, recent_drives=recent_drives)

@company_bp.route('/drives')
@company_required
def drives():
    """List all drives created by this company."""
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', 'all')

    query = PlacementDrive.query.filter_by(company_id=current_user.id)

    if status != 'all':
        query = query.filter_by(approval_status=ApprovalStatus(status))

    drives = query.order_by(PlacementDrive.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )

    return render_template('company/drives.html', drives=drives, status=status)

@company_bp.route('/drive/create', methods=['GET', 'POST'])
@company_required
def create_drive():
    """Create a new placement drive."""
    form = PlacementDriveForm()

    if form.validate_on_submit():
        drive = PlacementDrive(
            company_id=current_user.id,
            title=form.title.data,
            description=form.description.data,
            job_role=form.job_role.data,
            salary_package=form.salary_package.data,
            location=form.location.data,
            min_cgpa=form.min_cgpa.data or 0.0,
            eligible_branches=form.eligible_branches.data,
            application_deadline=form.application_deadline.data,
            drive_date=form.drive_date.data,
            approval_status=ApprovalStatus.PENDING,
            is_approved=False
        )

        db.session.add(drive)
        db.session.commit()

        flash('Placement drive created successfully! It is pending admin approval.', 'success')
        return redirect(url_for('company.drives'))

    return render_template('company/create_drive.html', form=form)

@company_bp.route('/drive/<int:drive_id>/edit', methods=['GET', 'POST'])
@company_required
def edit_drive(drive_id):
    """Edit an existing placement drive."""
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=current_user.id).first_or_404()

    # Cannot edit if already approved and has applications
    if drive.approval_status == ApprovalStatus.APPROVED and drive.applications.count() > 0:
        flash('Cannot edit drive that has approved applications.', 'warning')
        return redirect(url_for('company.drives'))

    form = PlacementDriveForm(obj=drive)

    if form.validate_on_submit():
        drive.title = form.title.data
        drive.description = form.description.data
        drive.job_role = form.job_role.data
        drive.salary_package = form.salary_package.data
        drive.location = form.location.data
        drive.min_cgpa = form.min_cgpa.data or 0.0
        drive.eligible_branches = form.eligible_branches.data
        drive.application_deadline = form.application_deadline.data
        drive.drive_date = form.drive_date.data

        # Reset approval status if edited
        if drive.approval_status == ApprovalStatus.REJECTED:
            drive.approval_status = ApprovalStatus.PENDING
            drive.is_approved = False

        db.session.commit()
        flash('Placement drive updated successfully!', 'success')
        return redirect(url_for('company.drives'))

    return render_template('company/edit_drive.html', form=form, drive=drive)

@company_bp.route('/drive/<int:drive_id>/delete', methods=['POST'])
@company_required
def delete_drive(drive_id):
    """Delete a placement drive."""
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=current_user.id).first_or_404()

    # Check if there are applications
    if drive.applications.count() > 0:
        flash('Cannot delete drive with existing applications.', 'danger')
        return redirect(url_for('company.drives'))

    db.session.delete(drive)
    db.session.commit()

    flash('Placement drive deleted successfully.', 'success')
    return redirect(url_for('company.drives'))

@company_bp.route('/drive/<int:drive_id>/applicants')
@company_required
def view_applicants(drive_id):
    """View all applicants for a specific drive."""
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=current_user.id).first_or_404()

    status_filter = request.args.get('status', 'all')

    query = Application.query.filter_by(drive_id=drive_id)

    if status_filter != 'all':
        query = query.filter_by(status=ApplicationStatus(status_filter))

    applications = query.order_by(Application.applied_at.desc()).all()

    return render_template('company/applicants.html', 
                         drive=drive, 
                         applications=applications,
                         status_filter=status_filter)

@company_bp.route('/application/<int:application_id>/update', methods=['GET', 'POST'])
@company_required
def update_application(application_id):
    """Update application status."""
    application = Application.query.join(PlacementDrive).filter(
        Application.id == application_id,
        PlacementDrive.company_id == current_user.id
    ).first_or_404()

    form = ApplicationStatusForm(obj=application)

    if form.validate_on_submit():
        old_status = application.status
        new_status = ApplicationStatus(form.status.data)

        application.status = new_status
        application.company_notes = form.notes.data
        db.session.commit()

        flash(f'Application status updated from {old_status.value} to {new_status.value}.', 'success')
        return redirect(url_for('company.view_applicants', drive_id=application.drive_id))

    return render_template('company/update_application.html', 
                         application=application, 
                         form=form)
