# app/config.py
"""
Application Configuration Settings
"""

import os


class Config:
    """Base configuration"""

    SECRET_KEY = "e10b33866c26775216010f36c7cbd228d46cdbd3a2f3e61f"
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    UPLOAD_FOLDER = "datasets/uploaded_resumes"
    DATASET_FOLDER = "datasets"
    ALLOWED_EXTENSIONS = {"pdf", "docx", "doc", "txt"}

    # File paths for CSV datasets
    USERS_CSV = "datasets/users.csv"
    JOBS_CSV = "datasets/jobs.csv"
    RESUMES_CSV = "datasets/resumes.csv"
    RANKINGS_CSV = "datasets/rankings.csv"

    # Role definitions
    ROLES = {
        "admin": "Administrator - Can see all data",
        "recruiter": "Recruiter - Can see own jobs and all candidates",
        "viewer": "Viewer - Can only view, no upload permissions",
    }
