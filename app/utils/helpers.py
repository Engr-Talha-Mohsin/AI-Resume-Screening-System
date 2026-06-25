# app/utils/helpers.py
"""
Helper Utilities
Common helper functions used across the application
"""

import hashlib
import os

from werkzeug.utils import secure_filename


def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password, hashed_password):
    """Verify password against hash"""
    return hash_password(password) == hashed_password


def allowed_file(filename, allowed_extensions):
    """Check if file extension is allowed"""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions


def save_uploaded_file(file, upload_folder):
    """Save uploaded file with secure filename"""
    if file and file.filename:
        filename = secure_filename(file.filename)
        filepath = os.path.join(upload_folder, filename)

        # Handle duplicate filenames
        counter = 1
        while os.path.exists(filepath):
            name, ext = os.path.splitext(filename)
            filepath = os.path.join(upload_folder, f"{name}_{counter}{ext}")
            counter += 1

        file.save(filepath)
        return filepath
    return None


def get_file_size(filepath):
    """Get file size in MB"""
    try:
        size = os.path.getsize(filepath)
        return round(size / (1024 * 1024), 2)
    except:
        return 0


def format_percentage(value):
    """Format number as percentage"""
    return f"{value}%"


def get_badge_class(match_percentage):
    """Get CSS class for match percentage badge"""
    if match_percentage >= 80:
        return "badge-excellent"
    elif match_percentage >= 65:
        return "badge-good"
    elif match_percentage >= 50:
        return "badge-average"
    else:
        return "badge-low"
