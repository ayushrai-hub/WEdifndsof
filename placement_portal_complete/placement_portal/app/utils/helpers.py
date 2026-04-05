import os
import uuid
from werkzeug.utils import secure_filename
from flask import current_app

def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and            filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

def save_resume(file, username):
    """Save resume file with unique filename."""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Add unique prefix to prevent overwriting
        unique_filename = f"{uuid.uuid4().hex}_{username}_{filename}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        return unique_filename
    return None

def delete_resume(filename):
    """Delete resume file."""
    if filename:
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        if os.path.exists(filepath):
            os.remove(filepath)
            return True
    return False

def format_datetime(value, format='%Y-%m-%d %H:%M'):
    """Format datetime for templates."""
    if value is None:
        return ""
    return value.strftime(format)

def truncate_text(text, length=100):
    """Truncate text to specified length."""
    if text is None:
        return ""
    if len(text) <= length:
        return text
    return text[:length].rsplit(' ', 1)[0] + '...'
