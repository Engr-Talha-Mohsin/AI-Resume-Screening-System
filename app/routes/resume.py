# app/routes/resume.py
"""
Resume Management Routes
Handles resume upload, job posting, and candidate ranking with user isolation
"""

import os
from datetime import datetime

import pandas as pd
from flask import (
    Blueprint,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from app.config import Config
from app.services.csv_handler import (
    get_next_id,
    get_user_jobs,
    get_user_rankings,
    get_user_resumes,
    read_csv,
    write_csv,
)
from app.services.matcher import ATSMatcher
from app.services.resume_parser import ResumeParser
from app.utils.helpers import allowed_file, save_uploaded_file

resume_bp = Blueprint("resume", __name__)


def require_permission(required_role="recruiter"):
    """Check if user has required permissions"""
    if "user_id" not in session:
        return False, "Please login first"

    user_role = session.get("user_role", "viewer")
    role_hierarchy = {"admin": 3, "recruiter": 2, "viewer": 1}

    if role_hierarchy.get(user_role, 0) < role_hierarchy.get(required_role, 0):
        return False, "Insufficient permissions"

    return True, ""


@resume_bp.route("/upload-resume", methods=["GET", "POST"])
def upload_resume():
    """Upload and parse resume"""
    allowed, msg = require_permission("recruiter")
    if not allowed:
        flash(msg, "error")
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        # Check if file was uploaded
        if "resume_file" not in request.files:
            flash("No file selected", "error")
            return redirect(request.url)

        file = request.files["resume_file"]

        if file.filename == "":
            flash("No file selected", "error")
            return redirect(request.url)

        if not allowed_file(file.filename, Config.ALLOWED_EXTENSIONS):
            flash("Invalid file type. Allowed types: PDF, DOCX, DOC, TXT", "error")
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

        # Add resume ID and uploader info
        parsed_data["resume_id"] = get_next_id("datasets/resumes.csv", "resume_id")
        parsed_data["uploaded_by"] = session["user_id"]
        parsed_data["uploaded_by_name"] = session["user_name"]
        parsed_data["uploaded_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Save to CSV
        write_csv("datasets/resumes.csv", parsed_data)

        flash(
            f'Resume uploaded and parsed successfully! Candidate: {parsed_data["candidate_name"]}',
            "success",
        )
        return redirect(url_for("resume.view_resumes"))

    return render_template("dashboard/upload_resume.html")


@resume_bp.route("/resumes")
def view_resumes():
    """View uploaded resumes based on user permissions"""
    if "user_id" not in session:
        flash("Please login to view resumes", "error")
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]
    user_role = session.get("user_role", "recruiter")

    resumes = get_user_resumes(user_id, user_role)

    return render_template(
        "dashboard/resumes.html", resumes=resumes, user_role=user_role
    )


@resume_bp.route("/post-job", methods=["GET", "POST"])
def post_job():
    """Post a new job description"""
    allowed, msg = require_permission("recruiter")
    if not allowed:
        flash(msg, "error")
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        job_title = request.form.get("job_title", "").strip()
        job_description = request.form.get("job_description", "").strip()
        required_skills = request.form.get("required_skills", "").strip()

        if not job_title or not job_description:
            flash("Job title and description are required", "error")
            return render_template("dashboard/post_job.html")

        job_data = {
            "job_id": get_next_id("datasets/jobs.csv", "job_id"),
            "job_title": job_title,
            "job_description": job_description,
            "required_skills": required_skills,
            "created_by": session["user_id"],
            "created_by_name": session["user_name"],
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

        write_csv("datasets/jobs.csv", job_data)
        flash("Job posted successfully!", "success")
        return redirect(url_for("resume.view_jobs"))

    return render_template("dashboard/post_job.html")


@resume_bp.route("/jobs")
def view_jobs():
    """View posted jobs based on user permissions"""
    if "user_id" not in session:
        flash("Please login to view jobs", "error")
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]
    user_role = session.get("user_role", "recruiter")

    jobs = get_user_jobs(user_id, user_role)

    return render_template("dashboard/jobs.html", jobs=jobs, user_role=user_role)


@resume_bp.route("/rank/<int:job_id>")
def rank_candidates(job_id):
    """Rank candidates for a specific job"""
    allowed, msg = require_permission("recruiter")
    if not allowed:
        flash(msg, "error")
        return redirect(url_for("auth.login"))

    # Check if user has access to this job
    user_id = session["user_id"]
    user_role = session.get("user_role", "recruiter")

    jobs_df = read_csv("datasets/jobs.csv")
    job = jobs_df[jobs_df["job_id"] == job_id]

    if job.empty:
        flash("Job not found", "error")
        return redirect(url_for("resume.view_jobs"))

    job_data = job.iloc[0]

    # Check permission
    if user_role != "admin" and int(job_data["created_by"]) != user_id:
        flash("You do not have permission to rank candidates for this job", "error")
        return redirect(url_for("resume.view_jobs"))

    matcher = ATSMatcher()
    rankings = matcher.match_resumes_to_job(job_id, user_id)

    if not rankings:
        flash("No resumes found to rank or error in matching", "warning")
        return redirect(url_for("resume.view_jobs"))

    return render_template("dashboard/ranking.html", rankings=rankings, job=job_data)


@resume_bp.route("/rankings")
def view_rankings():
    """View all candidate rankings based on user permissions"""
    if "user_id" not in session:
        flash("Please login to view rankings", "error")
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]
    user_role = session.get("user_role", "recruiter")

    rankings = get_user_rankings(user_id, user_role)

    # Sort by match percentage
    if rankings:
        rankings_df = pd.DataFrame(rankings)
        rankings_df = rankings_df.sort_values("match_percentage", ascending=False)
        rankings = rankings_df.to_dict("records")

    return render_template(
        "dashboard/all_rankings.html", rankings=rankings, user_role=user_role
    )


@resume_bp.route("/delete-resume/<int:resume_id>")
def delete_resume(resume_id):
    """Delete a resume with permission check"""
    if "user_id" not in session:
        flash("Please login to delete resumes", "error")
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]
    user_role = session.get("user_role", "recruiter")

    # Check if user has permission
    resumes_df = read_csv("datasets/resumes.csv")
    resume = resumes_df[resumes_df["resume_id"] == resume_id]

    if resume.empty:
        flash("Resume not found", "error")
        return redirect(url_for("resume.view_resumes"))

    resume_data = resume.iloc[0]

    # Admin can delete any, users can delete only their uploads
    if user_role != "admin" and int(resume_data.get("uploaded_by", 0)) != user_id:
        flash("You do not have permission to delete this resume", "error")
        return redirect(url_for("resume.view_resumes"))

    from app.services.csv_handler import delete_from_csv

    delete_from_csv("datasets/resumes.csv", "resume_id", resume_id)
    flash("Resume deleted successfully", "success")
    return redirect(url_for("resume.view_resumes"))


@resume_bp.route("/delete-job/<int:job_id>")
def delete_job(job_id):
    """Delete a job posting with permission check"""
    if "user_id" not in session:
        flash("Please login to delete jobs", "error")
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]
    user_role = session.get("user_role", "recruiter")

    # Check if user has permission
    jobs_df = read_csv("datasets/jobs.csv")
    job = jobs_df[jobs_df["job_id"] == job_id]

    if job.empty:
        flash("Job not found", "error")
        return redirect(url_for("resume.view_jobs"))

    job_data = job.iloc[0]

    # Admin can delete any, users can delete only their jobs
    if user_role != "admin" and int(job_data["created_by"]) != user_id:
        flash("You do not have permission to delete this job", "error")
        return redirect(url_for("resume.view_jobs"))

    from app.services.csv_handler import delete_from_csv

    delete_from_csv("datasets/jobs.csv", "job_id", job_id)
    flash("Job deleted successfully", "success")
    return redirect(url_for("resume.view_jobs"))


@resume_bp.route("/search-resumes")
def search_resumes():
    """Search resumes with filters"""
    if "user_id" not in session:
        return jsonify({"error": "Not authenticated"}), 401

    query = request.args.get("q", "").lower()
    skill_filter = request.args.get("skill", "").lower()

    user_id = session["user_id"]
    user_role = session.get("user_role", "recruiter")

    resumes = get_user_resumes(user_id, user_role)

    # Apply filters
    filtered_resumes = []
    for resume in resumes:
        if query:
            name_match = query in str(resume.get("candidate_name", "")).lower()
            email_match = query in str(resume.get("email", "")).lower()
            skills_match = query in str(resume.get("skills", "")).lower()
            if not (name_match or email_match or skills_match):
                continue

        if skill_filter:
            if skill_filter not in str(resume.get("skills", "")).lower():
                continue

        filtered_resumes.append(resume)

    return jsonify({"resumes": filtered_resumes, "total": len(filtered_resumes)})
