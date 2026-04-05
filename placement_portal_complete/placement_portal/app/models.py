from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import enum

db = SQLAlchemy()

class UserRole(enum.Enum):
    ADMIN = "admin"
    STUDENT = "student"
    COMPANY = "company"

class ApplicationStatus(enum.Enum):
    PENDING = "pending"
    SHORTLISTED = "shortlisted"
    SELECTED = "selected"
    REJECTED = "rejected"

class ApprovalStatus(enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

# Association table for many-to-many if needed in future
# Keeping it simple with foreign keys for now

class Admin(UserMixin, db.Model):
    __tablename__ = 'admins'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_role(self):
        return UserRole.ADMIN

    def __repr__(self):
        return f'<Admin {self.username}>'

class Student(UserMixin, db.Model):
    __tablename__ = 'students'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)

    # Profile fields
    full_name = db.Column(db.String(120), nullable=False)
    roll_number = db.Column(db.String(50), unique=True, nullable=False)
    cgpa = db.Column(db.Float, nullable=False)
    branch = db.Column(db.String(50), nullable=False)
    graduation_year = db.Column(db.Integer, nullable=False)
    phone = db.Column(db.String(20))
    resume_path = db.Column(db.String(255))

    # Status
    is_blacklisted = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    applications = db.relationship('Application', backref='student', lazy='dynamic', cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_role(self):
        return UserRole.STUDENT

    def can_apply(self):
        return not self.is_blacklisted

    def __repr__(self):
        return f'<Student {self.username}>'

class Company(UserMixin, db.Model):
    __tablename__ = 'companies'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)

    # Company details
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)
    website = db.Column(db.String(255))
    industry = db.Column(db.String(100))
    location = db.Column(db.String(100))

    # Approval status
    approval_status = db.Column(db.Enum(ApprovalStatus), default=ApprovalStatus.PENDING)
    admin_notes = db.Column(db.Text)  # Notes from admin during approval/rejection

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    drives = db.relationship('PlacementDrive', backref='company', lazy='dynamic', cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_role(self):
        return UserRole.COMPANY

    def is_approved(self):
        return self.approval_status == ApprovalStatus.APPROVED

    def __repr__(self):
        return f'<Company {self.name}>'

class PlacementDrive(db.Model):
    __tablename__ = 'placement_drives'

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False, index=True)

    # Drive details
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    job_role = db.Column(db.String(100), nullable=False)
    salary_package = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100))

    # Eligibility
    min_cgpa = db.Column(db.Float, default=0.0)
    eligible_branches = db.Column(db.String(255))  # Comma-separated or JSON

    # Drive status
    is_approved = db.Column(db.Boolean, default=False)
    approval_status = db.Column(db.Enum(ApprovalStatus), default=ApprovalStatus.PENDING)

    # Timeline
    application_deadline = db.Column(db.DateTime, nullable=False)
    drive_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    applications = db.relationship('Application', backref='drive', lazy='dynamic', cascade='all, delete-orphan')

    def is_active(self):
        return (self.approval_status == ApprovalStatus.APPROVED and 
                datetime.utcnow() < self.application_deadline)

    def __repr__(self):
        return f'<PlacementDrive {self.title}>'

class Application(db.Model):
    __tablename__ = 'applications'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, index=True)
    drive_id = db.Column(db.Integer, db.ForeignKey('placement_drives.id'), nullable=False, index=True)

    # Application status
    status = db.Column(db.Enum(ApplicationStatus), default=ApplicationStatus.PENDING)

    # Timestamps
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Company notes
    company_notes = db.Column(db.Text)

    # Constraints
    __table_args__ = (
        db.UniqueConstraint('student_id', 'drive_id', name='unique_student_drive_application'),
    )

    def __repr__(self):
        return f'<Application {self.id}: Student {self.student_id} -> Drive {self.drive_id}>'
