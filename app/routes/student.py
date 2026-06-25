# app/routes/student.py
"""
Student Routes
Handles student dashboard, resume upload, and job applications
"""

import os
from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app.config import Config
from app.services.csv_handler import (
    delete_from_csv,  # <-- Make sure update_csv is here
    get_all_active_jobs,
    get_applications_by_student,
    get_next_id,
    get_resumes_by_student,
    read_csv,
    update_csv,
    # ... other imports
    write_csv,
)
from app.services.matcher import ATSMatcher
from app.services.resume_parser import ResumeParser
from app.utils.helpers import allowed_file, save_uploaded_file

student_bp = Blueprint("student", __name__, url_prefix="/student")


def require_student():
    """Check if user is a student"""
    if "user_id" not in session or session.get("user_role") != "student":
        return False
    return True


@student_bp.before_request
def check_student():
    """Check student access"""
    if not require_student():
        flash("Student access required! Please login as student.", "error")
        return redirect(url_for("auth.login"))


@student_bp.route("/dashboard")
def student_dashboard():
    """Student dashboard"""
    if not require_student():
        return redirect(url_for("auth.login"))

    student_id = session["user_id"]

    # Get student's data
    resumes = get_resumes_by_student(student_id)
    applications = get_applications_by_student(student_id)
    active_jobs = get_all_active_jobs()

    stats = {
        "total_resumes": len(resumes),
        "total_applications": len(applications),
        "active_jobs": len(active_jobs),
        "shortlisted": len(
            [app for app in applications if app.get("status") == "shortlisted"]
        ),
    }

    return render_template(
        "student/student_dashboard.html",
        stats=stats,
        resumes=resumes,
        applications=applications,
        active_jobs=active_jobs,
    )


@student_bp.route("/upload-resume", methods=["GET", "POST"])
def upload_resume():
    """Upload resume for student"""
    if not require_student():
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        if "resume_file" not in request.files:
            flash("No file selected", "error")
            return redirect(request.url)

        file = request.files["resume_file"]

        if file.filename == "":
            flash("No file selected", "error")
            return redirect(request.url)

        if not allowed_file(file.filename, Config.ALLOWED_EXTENSIONS):
            flash("Invalid file type. Allowed: PDF, DOCX, DOC, TXT", "error")
            return redirect(request.url)

        # Save file
        filepath = save_uploaded_file(file, Config.UPLOAD_FOLDER)

        if not filepath:
            flash("Error saving file", "error")
            return redirect(request.url)

        # Parse resume
        parser = ResumeParser()
        parsed_data = parser.parse_resume(filepath)

        if not parsed_data:
            flash("Error parsing resume. Please check the file format.", "error")
            return redirect(request.url)

        # Add student info
        parsed_data["resume_id"] = get_next_id("datasets/resumes.csv", "resume_id")
        parsed_data["student_id"] = session["user_id"]
        parsed_data["uploaded_resume_path"] = filepath
        parsed_data["uploaded_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        parsed_data["status"] = "active"

        # Save to CSV
        write_csv("datasets/resumes.csv", parsed_data)

        flash("Resume uploaded and parsed successfully!", "success")
        return redirect(url_for("student.student_dashboard"))

    # Get existing resumes for display
    student_id = session["user_id"]
    resumes = get_resumes_by_student(student_id)

    return render_template("student/upload_resume.html", resumes=resumes)


@student_bp.route("/job-listings")
def job_listings():
    """View all active job listings"""
    if not require_student():
        return redirect(url_for("auth.login"))

    jobs = get_all_active_jobs()
    student_id = session["user_id"]

    # Get student's resumes
    resumes = get_resumes_by_student(student_id)
    has_resume = len(resumes) > 0

    return render_template(
        "student/job_listings.html", jobs=jobs, has_resume=has_resume, resumes=resumes
    )


@student_bp.route("/apply-job/<int:job_id>/<int:resume_id>")
def apply_job(job_id, resume_id):
    """Apply for a job"""
    if not require_student():
        return redirect(url_for("auth.login"))

    student_id = session["user_id"]

    # Get job details
    jobs_df = read_csv("datasets/jobs.csv")
    job = jobs_df[jobs_df["job_id"] == job_id]

    if job.empty:
        flash("Job not found", "error")
        return redirect(url_for("student.job_listings"))

    job = job.iloc[0]

    # Get resume details
    resumes_df = read_csv("datasets/resumes.csv")
    resume = resumes_df[
        (resumes_df["resume_id"] == resume_id)
        & (resumes_df["student_id"] == student_id)
    ]

    if resume.empty:
        flash("Resume not found", "error")
        return redirect(url_for("student.job_listings"))

    resume = resume.iloc[0]

    # Check if already applied
    applications_df = read_csv("datasets/applications.csv")
    if not applications_df.empty:
        existing = applications_df[
            (applications_df["student_id"] == student_id)
            & (applications_df["job_id"] == job_id)
        ]
        if not existing.empty:
            flash("You have already applied for this job!", "warning")
            return redirect(url_for("student.job_listings"))

    # Calculate match percentage
    matcher = ATSMatcher()
    job_text = matcher.preprocess_job_description(str(job["job_description"]))

    # Create a list with just this resume's text
    resume_data = {
        "skills": str(resume.get("skills", "")),
        "education": str(resume.get("education", "")),
        "experience": str(resume.get("experience", "")),
    }
    resume_text = [matcher.preprocess_resume(resume_data)]

    similarities = matcher.calculate_similarity(job_text, resume_text)
    match_percentage = round(similarities[0] * 100, 2) if len(similarities) > 0 else 0

    # Create application
    application_data = {
        "application_id": get_next_id("datasets/applications.csv", "application_id"),
        "student_id": student_id,
        "student_name": session["user_name"],
        "job_id": job_id,
        "job_title": str(job["job_title"]),
        "resume_id": resume_id,
        "match_percentage": match_percentage,
        "status": "pending",
        "applied_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "reviewed_at": "",
        "reviewed_by": "",
    }

    write_csv("datasets/applications.csv", application_data)

    flash(
        f"Application submitted successfully! Match Score: {match_percentage}%",
        "success",
    )
    return redirect(url_for("student.my_applications"))


@student_bp.route("/my-applications")
def my_applications():
    """View student's applications"""
    if not require_student():
        return redirect(url_for("auth.login"))

    student_id = session["user_id"]
    applications = get_applications_by_student(student_id)

    return render_template("student/my_applications.html", applications=applications)


@student_bp.route("/delete-resume/<int:resume_id>")
def delete_resume(resume_id):
    """Delete a resume"""
    if not require_student():
        return redirect(url_for("auth.login"))

    student_id = session["user_id"]

    # Check if resume belongs to student
    resumes_df = read_csv("datasets/resumes.csv")
    resume = resumes_df[
        (resumes_df["resume_id"] == resume_id)
        & (resumes_df["student_id"] == student_id)
    ]

    if resume.empty:
        flash("Resume not found or access denied", "error")
        return redirect(url_for("student.student_dashboard"))

    delete_from_csv("datasets/resumes.csv", "resume_id", resume_id)

    flash("Resume deleted successfully", "success")
    return redirect(url_for("student.student_dashboard"))


@student_bp.route("/edit-resume-name/<int:resume_id>", methods=["POST"])
def edit_resume_name(resume_id):
    """Edit candidate name for a resume"""
    if not require_student():
        flash("Student access required!", "error")
        return redirect(url_for("auth.login"))

    student_id = session["user_id"]
    new_name = request.form.get("candidate_name", "").strip()

    if not new_name:
        flash("Name cannot be empty", "error")
        return redirect(request.referrer or url_for("student.student_dashboard"))

    # Verify the resume belongs to this student
    resumes_df = read_csv("datasets/resumes.csv")
    resume = resumes_df[
        (resumes_df["resume_id"] == resume_id)
        & (resumes_df["student_id"] == student_id)
    ]

    if resume.empty:
        flash("Resume not found or access denied", "error")
        return redirect(url_for("student.student_dashboard"))

    # Update the name
    update_dict = {"candidate_name": new_name}
    if update_csv("datasets/resumes.csv", "resume_id", resume_id, update_dict):
        # Also update name in rankings if exists
        old_name = resume.iloc[0]["candidate_name"]
        update_csv(
            "datasets/rankings.csv",
            "candidate_name",
            old_name,
            {"candidate_name": new_name},
        )
        # Also update in applications
        update_csv(
            "datasets/applications.csv",
            "student_id",
            student_id,
            {"student_name": new_name},
        )

        flash(f"Name updated to '{new_name}' successfully!", "success")
    else:
        flash("Error updating name", "error")

    return redirect(request.referrer or url_for("student.student_dashboard"))
