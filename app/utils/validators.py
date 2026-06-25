# app/utils/validators.py
"""
Input Validators
Validates user inputs and form data
"""

import re


def validate_email(email):
    """Validate email format"""
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return re.match(pattern, email) is not None


def validate_password(password):
    """Validate password strength"""
    if len(password) < 6:
        return False, "Password must be at least 6 characters"
    return True, ""


def validate_required(value, field_name):
    """Validate required field"""
    if not value or not value.strip():
        return False, f"{field_name} is required"
    return True, ""


def validate_file_type(filename, allowed_extensions):
    """Validate file type"""
    if "." not in filename:
        return False, "Invalid file format"

    ext = filename.rsplit(".", 1)[1].lower()
    if ext not in allowed_extensions:
        return False, f"File type .{ext} is not allowed"

    return True, ""
