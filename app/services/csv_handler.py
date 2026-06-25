# app/services/csv_handler.py
"""
CSV Data Handler - Manages all CSV file operations
Handles reading, writing, and managing CSV datasets with admin approval system
"""

import os
from datetime import datetime

import numpy as np
import pandas as pd

from app.utils.helpers import hash_password


def initialize_datasets():
    """Initialize all CSV datasets with proper structure"""

    # Users CSV with approval status
    if not os.path.exists("datasets/users.csv"):
        users_df = pd.DataFrame(
            columns=[
                "user_id",
                "full_name",
                "email",
                "password",
                "role",
                "status",
                "created_at",
                "approved_at",
                "approved_by",
            ]
        )
        users_df.to_csv("datasets/users.csv", index=False)

        # Create permanent admin user
        admin_data = {
            "user_id": 1,
            "full_name": "System Administrator",
            "email": "admin@vternship.com",
            "password": hash_password("Admin@123"),
            "role": "admin",
            "status": "approved",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "approved_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "approved_by": "system",
        }
        admin_df = pd.DataFrame([admin_data])
        admin_df.to_csv("datasets/users.csv", index=False)

        # Create a demo recruiter (pre-approved)
        recruiter_data = {
            "user_id": 2,
            "full_name": "Demo Recruiter",
            "email": "recruiter@demo.com",
            "password": hash_password("Recruit@123"),
            "role": "recruiter",
            "status": "approved",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "approved_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "approved_by": "system",
        }
        recruiter_df = pd.DataFrame([recruiter_data])
        users_df = pd.concat([admin_df, recruiter_df], ignore_index=True)
        users_df.to_csv("datasets/users.csv", index=False)

        # Create a demo student (pre-approved)
        student_data = {
            "user_id": 3,
            "full_name": "Demo Student",
            "email": "student@demo.com",
            "password": hash_password("Student@123"),
            "role": "student",
            "status": "approved",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "approved_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "approved_by": "system",
        }
        student_df = pd.DataFrame([student_data])
        users_df = pd.read_csv("datasets/users.csv")
        users_df = pd.concat([users_df, student_df], ignore_index=True)
        users_df.to_csv("datasets/users.csv", index=False)

    # Jobs CSV
    if not os.path.exists("datasets/jobs.csv"):
        jobs_df = pd.DataFrame(
            columns=[
                "job_id",
                "job_title",
                "job_description",
                "required_skills",
                "company_name",
                "location",
                "job_type",
                "salary_range",
                "created_by",
                "created_by_name",
                "status",
                "created_at",
            ]
        )
        jobs_df.to_csv("datasets/jobs.csv", index=False)

    # Resumes CSV
    if not os.path.exists("datasets/resumes.csv"):
        resumes_df = pd.DataFrame(
            columns=[
                "resume_id",
                "student_id",
                "candidate_name",
                "email",
                "phone",
                "skills",
                "education",
                "experience",
                "uploaded_resume_path",
                "uploaded_at",
                "status",
            ]
        )
        resumes_df.to_csv("datasets/resumes.csv", index=False)

    # Rankings CSV
    if not os.path.exists("datasets/rankings.csv"):
        rankings_df = pd.DataFrame(
            columns=[
                "ranking_id",
                "candidate_name",
                "candidate_email",
                "job_id",
                "job_title",
                "match_percentage",
                "recommendation",
                "ranked_by",
                "ranked_at",
                "status",
            ]
        )
        rankings_df.to_csv("datasets/rankings.csv", index=False)

    # Applications CSV (for student job applications)
    if not os.path.exists("datasets/applications.csv"):
        applications_df = pd.DataFrame(
            columns=[
                "application_id",
                "student_id",
                "student_name",
                "job_id",
                "job_title",
                "resume_id",
                "match_percentage",
                "status",
                "applied_at",
                "reviewed_at",
                "reviewed_by",
            ]
        )
        applications_df.to_csv("datasets/applications.csv", index=False)


def read_csv(file_path):
    """Read data from CSV file"""
    try:
        if os.path.exists(file_path):
            df = pd.read_csv(file_path)
            # Fill NaN values with empty string
            df = df.fillna("")
            return df
        return pd.DataFrame()
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return pd.DataFrame()


def write_csv(file_path, data_dict):
    """Write data to CSV file - FIXED VERSION"""
    try:
        # Read existing data
        df = read_csv(file_path)

        # Create new row as DataFrame
        new_row = pd.DataFrame([data_dict])

        # If existing dataframe is empty
        if df.empty:
            new_row.to_csv(file_path, index=False)
            print(f"✅ Created new CSV and saved to {file_path}")
            return True

        # Ensure both dataframes have the same columns
        # Get all columns from both dataframes
        all_columns = list(set(list(df.columns) + list(new_row.columns)))

        # Add missing columns to existing df
        for col in all_columns:
            if col not in df.columns:
                df[col] = ""

        # Add missing columns to new row
        for col in all_columns:
            if col not in new_row.columns:
                new_row[col] = ""

        # Reorder columns to match
        df = df[all_columns]
        new_row = new_row[all_columns]

        # Concatenate
        df = pd.concat([df, new_row], ignore_index=True)

        # Save to CSV
        df.to_csv(file_path, index=False)
        print(f"✅ Data saved to {file_path}. Total rows: {len(df)}")
        return True

    except Exception as e:
        print(f"❌ Error writing to CSV: {e}")
        import traceback

        traceback.print_exc()
        return False


def update_csv(file_path, condition_col, condition_val, update_dict):
    """Update rows in CSV file"""
    try:
        df = read_csv(file_path)
        if df.empty:
            return False

        # Convert condition_val to same type as column
        if condition_col in df.columns:
            df[condition_col] = df[condition_col].astype(type(condition_val))

        mask = df[condition_col] == condition_val
        if mask.any():
            for key, value in update_dict.items():
                df.loc[mask, key] = value
            df.to_csv(file_path, index=False)
            print(f"✅ Updated {file_path}")
            return True
        return False
    except Exception as e:
        print(f"❌ Error updating CSV: {e}")
        return False


def delete_from_csv(file_path, condition_col, condition_val):
    """Delete rows from CSV file"""
    try:
        df = read_csv(file_path)
        if df.empty:
            return False

        original_len = len(df)
        df = df[df[condition_col] != condition_val]

        if len(df) < original_len:
            df.to_csv(file_path, index=False)
            print(f"✅ Deleted from {file_path}. Remaining rows: {len(df)}")
            return True
        return False
    except Exception as e:
        print(f"❌ Error deleting from CSV: {e}")
        return False


def get_next_id(file_path, id_column):
    """Generate next ID for new records"""
    df = read_csv(file_path)
    if df.empty or id_column not in df.columns:
        return 1

    try:
        # Convert to numeric, replace errors with NaN
        ids = pd.to_numeric(df[id_column], errors="coerce")
        max_id = ids.max()
        return int(max_id) + 1 if pd.notna(max_id) else 1
    except:
        return 1


def get_pending_users():
    """Get users pending approval"""
    users_df = read_csv("datasets/users.csv")
    if users_df.empty:
        return []
    pending = users_df[users_df["status"] == "pending"]
    return pending.to_dict("records")


def get_approved_recruiters():
    """Get all approved recruiters"""
    users_df = read_csv("datasets/users.csv")
    if users_df.empty:
        return []
    recruiters = users_df[
        (users_df["role"] == "recruiter") & (users_df["status"] == "approved")
    ]
    return recruiters.to_dict("records")


def get_user_by_id(user_id):
    """Get user by ID"""
    users_df = read_csv("datasets/users.csv")
    if users_df.empty:
        return None
    user = users_df[users_df["user_id"] == user_id]
    return user.iloc[0].to_dict() if not user.empty else None


def get_user_by_email(email):
    """Get user by email"""
    users_df = read_csv("datasets/users.csv")
    if users_df.empty:
        return None

    # Clean email for comparison
    email = str(email).strip().lower()
    users_df["email"] = users_df["email"].astype(str).str.strip().str.lower()

    user = users_df[users_df["email"] == email]
    return user.iloc[0].to_dict() if not user.empty else None


def get_jobs_by_recruiter(recruiter_id):
    """Get jobs posted by specific recruiter"""
    jobs_df = read_csv("datasets/jobs.csv")
    if jobs_df.empty:
        return []
    recruiter_jobs = jobs_df[jobs_df["created_by"] == recruiter_id]
    return recruiter_jobs.to_dict("records")


def get_all_active_jobs():
    """Get all active job listings"""
    jobs_df = read_csv("datasets/jobs.csv")
    if jobs_df.empty:
        return []
    active_jobs = jobs_df[jobs_df["status"] == "active"]
    return active_jobs.to_dict("records")


def get_resumes_by_student(student_id):
    """Get resumes uploaded by specific student"""
    resumes_df = read_csv("datasets/resumes.csv")
    if resumes_df.empty:
        return []
    student_resumes = resumes_df[resumes_df["student_id"] == student_id]
    return student_resumes.to_dict("records")


def get_applications_by_student(student_id):
    """Get applications by specific student"""
    applications_df = read_csv("datasets/applications.csv")
    if applications_df.empty:
        return []
    student_apps = applications_df[applications_df["student_id"] == student_id]
    return student_apps.to_dict("records")


def get_applications_by_job(job_id):
    """Get applications for specific job"""
    applications_df = read_csv("datasets/applications.csv")
    if applications_df.empty:
        return []
    job_apps = applications_df[applications_df["job_id"] == job_id]
    return job_apps.sort_values("match_percentage", ascending=False).to_dict("records")


def get_user_jobs(user_id, user_role="recruiter"):
    """Get jobs based on user role"""
    jobs_df = read_csv("datasets/jobs.csv")
    if jobs_df.empty:
        return []

    # Admin can see all jobs
    if user_role == "admin":
        return jobs_df.to_dict("records")

    # Regular users see only their jobs
    user_jobs = jobs_df[jobs_df["created_by"] == user_id]
    return user_jobs.to_dict("records")


def get_user_resumes(user_id, user_role="recruiter"):
    """Get resumes based on user role"""
    resumes_df = read_csv("datasets/resumes.csv")
    if resumes_df.empty:
        return []

    # Admin can see all resumes
    if user_role == "admin":
        return resumes_df.to_dict("records")

    # Regular users see all resumes (they need to match with their jobs)
    return resumes_df.to_dict("records")


def get_user_rankings(user_id, user_role="recruiter"):
    """Get rankings based on user role"""
    rankings_df = read_csv("datasets/rankings.csv")
    if rankings_df.empty:
        return []

    # Check if ranked_by column exists
    if "ranked_by" not in rankings_df.columns:
        if user_role == "admin":
            return rankings_df.to_dict("records")
        else:
            return []

    # Admin can see all rankings
    if user_role == "admin":
        return rankings_df.to_dict("records")

    # Regular users see rankings they created
    user_rankings = rankings_df[rankings_df["ranked_by"] == user_id]
    return user_rankings.to_dict("records")


def get_user_stats(user_id, user_role="recruiter"):
    """Get statistics based on user role"""
    stats = {"total_jobs": 0, "total_resumes": 0, "total_rankings": 0, "avg_match": 0}

    jobs = get_user_jobs(user_id, user_role)
    resumes = get_user_resumes(user_id, user_role)
    rankings = get_user_rankings(user_id, user_role)

    stats["total_jobs"] = len(jobs)
    stats["total_resumes"] = len(resumes)
    stats["total_rankings"] = len(rankings)

    if rankings:
        rankings_df = pd.DataFrame(rankings)
        if "match_percentage" in rankings_df.columns:
            stats["avg_match"] = round(rankings_df["match_percentage"].mean(), 2)

    return stats


def debug_print_csv(file_path):
    """Debug function to print CSV contents"""
    try:
        df = read_csv(file_path)
        print(f"\n📄 {file_path}:")
        print(f"   Rows: {len(df)}")
        print(f"   Columns: {list(df.columns)}")
        if not df.empty:
            print(f"   Data:\n{df.to_string()}")
        print()
    except Exception as e:
        print(f"❌ Error reading {file_path}: {e}")
