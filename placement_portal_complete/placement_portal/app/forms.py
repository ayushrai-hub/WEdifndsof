from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms import StringField, PasswordField, SelectField, FloatField, TextAreaField, DateTimeField, SubmitField, IntegerField
from wtforms.validators import DataRequired, Email, Length, EqualTo, NumberRange, ValidationError, Optional, URL
from datetime import datetime

# Custom validators
def validate_future_date(form, field):
    """Validate that the date is in the future."""
    if field.data and field.data < datetime.now():
        raise ValidationError('Date must be in the future.')

def validate_cgpa_range(form, field):
    """Validate CGPA is between 0 and 10."""
    if field.data is not None and (field.data < 0 or field.data > 10):
        raise ValidationError('CGPA must be between 0 and 10.')

# Auth Forms
class LoginForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(message='Username is required'),
        Length(min=3, max=80, message='Username must be between 3 and 80 characters')
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message='Password is required')
    ])
    submit = SubmitField('Login')

class StudentRegistrationForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(message='Username is required'),
        Length(min=3, max=80, message='Username must be between 3 and 80 characters')
    ])
    email = StringField('Email', validators=[
        DataRequired(message='Email is required'),
        Email(message='Please enter a valid email address'),
        Length(max=120, message='Email must be less than 120 characters')
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message='Password is required'),
        Length(min=6, message='Password must be at least 6 characters')
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(message='Please confirm your password'),
        EqualTo('password', message='Passwords must match')
    ])
    full_name = StringField('Full Name', validators=[
        DataRequired(message='Full name is required'),
        Length(min=2, max=120, message='Full name must be between 2 and 120 characters')
    ])
    roll_number = StringField('Roll Number', validators=[
        DataRequired(message='Roll number is required'),
        Length(min=3, max=50, message='Roll number must be between 3 and 50 characters')
    ])
    cgpa = FloatField('CGPA', validators=[
        DataRequired(message='CGPA is required'),
        validate_cgpa_range
    ])
    branch = SelectField('Branch', validators=[DataRequired()], choices=[
        ('', 'Select Branch'),
        ('CSE', 'Computer Science & Engineering'),
        ('ECE', 'Electronics & Communication'),
        ('ME', 'Mechanical Engineering'),
        ('CE', 'Civil Engineering'),
        ('EE', 'Electrical Engineering'),
        ('IT', 'Information Technology'),
        ('Other', 'Other')
    ])
    graduation_year = IntegerField('Graduation Year', validators=[
        DataRequired(message='Graduation year is required'),
        NumberRange(min=2024, max=2030, message='Graduation year must be between 2024 and 2030')
    ])
    phone = StringField('Phone Number', validators=[
        Optional(),
        Length(min=10, max=20, message='Phone number must be between 10 and 20 characters')
    ])
    submit = SubmitField('Register')

class CompanyRegistrationForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(message='Username is required'),
        Length(min=3, max=80, message='Username must be between 3 and 80 characters')
    ])
    email = StringField('Email', validators=[
        DataRequired(message='Email is required'),
        Email(message='Please enter a valid email address'),
        Length(max=120, message='Email must be less than 120 characters')
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message='Password is required'),
        Length(min=6, message='Password must be at least 6 characters')
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(message='Please confirm your password'),
        EqualTo('password', message='Passwords must match')
    ])
    name = StringField('Company Name', validators=[
        DataRequired(message='Company name is required'),
        Length(min=2, max=120, message='Company name must be between 2 and 120 characters')
    ])
    description = TextAreaField('Company Description', validators=[
        Optional(),
        Length(max=1000, message='Description must be less than 1000 characters')
    ])
    website = StringField('Website', validators=[
        Optional(),
        URL(message='Please enter a valid URL')
    ])
    industry = StringField('Industry', validators=[
        Optional(),
        Length(max=100, message='Industry must be less than 100 characters')
    ])
    location = StringField('Location', validators=[
        Optional(),
        Length(max=100, message='Location must be less than 100 characters')
    ])
    submit = SubmitField('Register')

# Student Profile Form
class StudentProfileForm(FlaskForm):
    full_name = StringField('Full Name', validators=[
        DataRequired(message='Full name is required'),
        Length(min=2, max=120)
    ])
    cgpa = FloatField('CGPA', validators=[
        DataRequired(message='CGPA is required'),
        validate_cgpa_range
    ])
    phone = StringField('Phone Number', validators=[
        Optional(),
        Length(min=10, max=20)
    ])
    resume = FileField('Resume (PDF, DOC, DOCX)', validators=[
        Optional(),
        FileAllowed(['pdf', 'doc', 'docx'], 'Only PDF, DOC, and DOCX files are allowed')
    ])
    submit = SubmitField('Update Profile')

# Company Drive Form
class PlacementDriveForm(FlaskForm):
    title = StringField('Drive Title', validators=[
        DataRequired(message='Title is required'),
        Length(min=5, max=200, message='Title must be between 5 and 200 characters')
    ])
    description = TextAreaField('Job Description', validators=[
        DataRequired(message='Description is required'),
        Length(min=20, max=2000, message='Description must be between 20 and 2000 characters')
    ])
    job_role = StringField('Job Role', validators=[
        DataRequired(message='Job role is required'),
        Length(min=2, max=100, message='Job role must be between 2 and 100 characters')
    ])
    salary_package = StringField('Salary Package', validators=[
        DataRequired(message='Salary package is required'),
        Length(max=100, message='Salary package must be less than 100 characters')
    ])
    location = StringField('Job Location', validators=[
        Optional(),
        Length(max=100, message='Location must be less than 100 characters')
    ])
    min_cgpa = FloatField('Minimum CGPA Required', validators=[
        Optional(),
        validate_cgpa_range
    ], default=0.0)
    eligible_branches = StringField('Eligible Branches (comma-separated)', validators=[
        Optional(),
        Length(max=255, message='Eligible branches must be less than 255 characters')
    ])
    application_deadline = DateTimeField('Application Deadline', validators=[
        DataRequired(message='Application deadline is required'),
        validate_future_date
    ], format='%Y-%m-%dT%H:%M')
    drive_date = DateTimeField('Drive Date', validators=[
        Optional(),
        validate_future_date
    ], format='%Y-%m-%dT%H:%M')
    submit = SubmitField('Create Drive')

# Admin approval form
class ApprovalForm(FlaskForm):
    action = SelectField('Action', choices=[
        ('approve', 'Approve'),
        ('reject', 'Reject')
    ], validators=[DataRequired()])
    notes = TextAreaField('Notes', validators=[
        Optional(),
        Length(max=500, message='Notes must be less than 500 characters')
    ])
    submit = SubmitField('Submit')

# Application status update form
class ApplicationStatusForm(FlaskForm):
    status = SelectField('Status', choices=[
        ('pending', 'Pending'),
        ('shortlisted', 'Shortlisted'),
        ('selected', 'Selected'),
        ('rejected', 'Rejected')
    ], validators=[DataRequired()])
    notes = TextAreaField('Notes', validators=[
        Optional(),
        Length(max=500, message='Notes must be less than 500 characters')
    ])
    submit = SubmitField('Update Status')
