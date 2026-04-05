# Placement Portal Application

A production-grade Placement Portal built with Flask, featuring role-based access control for Admins, Companies, and Students.

## Features

### Admin Panel
- Complete dashboard with statistics
- Manage student accounts (view, blacklist)
- Approve/reject company registrations
- Approve/reject placement drives
- View all applications across the platform

### Company Portal
- Registration with admin approval
- Create and manage placement drives
- View applicants for each drive
- Update application status (Pending, Shortlisted, Selected, Rejected)
- Dashboard with drive statistics

### Student Portal
- Self-registration
- Profile management with resume upload
- Browse approved placement drives
- Apply to eligible drives (CGPA-based filtering)
- Track application status
- View application history

## Tech Stack

- **Backend**: Flask 3.0.0
- **Frontend**: Jinja2 + Bootstrap 5
- **Database**: SQLite (programmatically created)
- **Authentication**: Flask-Login with session-based auth
- **Forms**: Flask-WTF with CSRF protection
- **File Uploads**: Resume upload support (PDF, DOC, DOCX)

## Installation

1. Clone or download the project
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the application:
   ```bash
   python run.py
   ```

5. Access the application at `http://localhost:5000`

## Default Credentials

### Admin (Pre-seeded)
- **Username**: admin
- **Password**: admin123

## Database Schema

### Tables
- **admins**: System administrators
- **students**: Student users with profile info
- **companies**: Company users with approval status
- **placement_drives**: Job drives created by companies
- **applications**: Student applications to drives

### Key Constraints
- Unique constraint on (student_id, drive_id) in applications table
- Companies must be approved before accessing the portal
- Drives must be approved before visible to students
- Students must meet CGPA requirements to apply

## Security Features

- Password hashing with Werkzeug
- CSRF protection on all forms
- Role-based access control
- Session-based authentication
- File upload validation
- Input validation and sanitization

## Project Structure

```
placement_portal/
├── app/
│   ├── __init__.py          # App factory
│   ├── models.py            # Database models
│   ├── forms.py             # WTForms
│   ├── config.py            # Configuration
│   ├── utils/
│   │   ├── decorators.py    # Access control decorators
│   │   └── helpers.py       # Utility functions
│   ├── routes/
│   │   ├── auth.py          # Authentication routes
│   │   ├── admin.py         # Admin routes
│   │   ├── company.py       # Company routes
│   │   ├── student.py       # Student routes
│   │   └── main.py          # Main routes
│   └── templates/
│       ├── base.html
│       ├── index.html
│       ├── auth/
│       ├── admin/
│       ├── company/
│       └── student/
├── uploads/resumes/         # Uploaded resumes
├── requirements.txt
├── run.py
└── README.md
```

## Usage Flow

### Admin Workflow
1. Login with admin credentials
2. Approve pending company registrations
3. Approve placement drives created by companies
4. Monitor all applications and student activity
5. Blacklist students if necessary

### Company Workflow
1. Register as a company
2. Wait for admin approval
3. Once approved, login and create placement drives
4. Review applicants and update their status
5. Track drive statistics

### Student Workflow
1. Register as a student
2. Complete profile and upload resume
3. Browse approved placement drives
4. Apply to eligible drives (meeting CGPA criteria)
5. Track application status

## Production Deployment

Before deploying to production:

1. Change the `SECRET_KEY` in `app/config.py`
2. Change the default admin password
3. Set `debug=False` in `run.py`
4. Configure a production WSGI server (Gunicorn, uWSGI)
5. Set up a reverse proxy (Nginx, Apache)
6. Enable HTTPS
7. Configure proper file storage (AWS S3, etc.) for resumes

## License

This project is for educational purposes.

## Support

For issues or questions, please refer to the code documentation or contact the development team.
