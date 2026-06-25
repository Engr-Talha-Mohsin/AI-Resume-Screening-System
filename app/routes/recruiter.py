# app/routes/recruiter.py
"""Recruiter specific routes"""

from datetime import datetime

import pandas as pd
from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app.config import Config
from app.services.csv_handler import (
    delete_from_csv,  # <-- Make sure update_csv is here
    get_applications_by_job,
    get_next_id,
    get_user_jobs,
    get_user_rankings,
    get_user_resumes,
    get_user_stats,
    read_csv,
    update_csv,
    # ... other imports
    write_csv,
)
from app.services.matcher import ATSMatcher
from app.services.resume_parser import ResumeParser
from app.utils.helpers import allowed_file, save_uploaded_file

recruiter_bp = Blueprint("recruiter", __name__, url_prefix="/recruiter")


def require_recruiter():
    """Check if user is recruiter or admin"""
    if "user_id" not in session:
        return False
    user_role = session.get("user_role", "")
    return user_role in ["recruiter", "admin"]


@recruiter_bp.before_request
def check_auth():
    """Check authentication for all recruiter routes"""
    if not require_recruiter():
        flash("Please login as recruiter to access this area.", "error")
        return redirect(url_for("auth.login"))


@recruiter_bp.route("/dashboard")
def dashboard():
    """Recruiter dashboard"""
    user_id = session["user_id"]
    user_role = session.get("user_role", "recruiter")

    stats = get_user_stats(user_id, user_role)
    jobs = get_user_jobs(user_id, user_role)
    resumes = get_user_resumes(user_id, user_role)
    rankings = get_user_rankings(user_id, user_role)

    # Limit for display
    recent_jobs = jobs[:5] if jobs else []
    recent_resumes = resumes[:5] if resumes else []

    # Sort rankings
    recent_rankings = []
    if rankings:
        df = pd.DataFrame(rankings)
        if not df.empty and "match_percentage" in df.columns:
            df = df.sort_values("match_percentage", ascending=False)
            recent_rankings = df.head(10).to_dict("records")

    return render_template(
        "recruiter/recruiter_dashboard.html",
        stats=stats,
        jobs=recent_jobs,
        resumes=recent_resumes,
        rankings=recent_rankings,
    )


@recruiter_bp.route("/post-job", methods=["GET", "POST"])
def post_job():
    """Post a new job"""
    if request.method == "POST":
        job_title = request.form.get("job_title", "").strip()
        job_description = request.form.get("job_description", "").strip()

        if not job_title or not job_description:
            flash("Job title and description are required", "error")
            return render_template("recruiter/post_job.html")

        job_data = {
            "job_id": get_next_id("datasets/jobs.csv", "job_id"),
            "job_title": job_title,
            "job_description": job_description,
            "required_skills": request.form.get("required_skills", "").strip(),
            "company_name": request.form.get("company_name", "").strip(),
            "location": request.form.get("location", "").strip(),
            "job_type": request.form.get("job_type", "Full-time"),
            "salary_range": request.form.get("salary_range", "").strip(),
            "created_by": session["user_id"],
            "created_by_name": session["user_name"],
            "status": request.form.get("status", "active"),
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

        write_csv("datasets/jobs.csv", job_data)
        flash("Job posted successfully!", "success")
        return redirect(url_for("recruiter.my_jobs"))

    return render_template("recruiter/post_job.html")


@recruiter_bp.route("/my-jobs")
def my_jobs():
    """View my jobs"""
    jobs = get_user_jobs(session["user_id"], session.get("user_role", "recruiter"))
    return render_template("recruiter/my_jobs.html", jobs=jobs)


@recruiter_bp.route("/upload-resume", methods=["GET", "POST"])
def upload_resume():
    """Upload resume"""
    if request.method == "POST":
        file = request.files.get("resume_file")

        if not file or file.filename == "":
            flash("No file selected", "error")
            return redirect(request.url)

        if not allowed_file(file.filename, Config.ALLOWED_EXTENSIONS):
            flash("Invalid file type. Allowed: PDF, DOCX, DOC, TXT", "error")
            return redirect(request.url)

        filepath = save_uploaded_file(file, Config.UPLOAD_FOLDER)

        if not filepath:
            flash("Error saving file", "error")
            return redirect(request.url)

        parser = ResumeParser()
        parsed = parser.parse_resume(filepath)

        if parsed:
            parsed["resume_id"] = get_next_id("datasets/resumes.csv", "resume_id")
            parsed["student_id"] = session["user_id"]
            parsed["uploaded_resume_path"] = filepath
            parsed["uploaded_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            parsed["status"] = "active"
            write_csv("datasets/resumes.csv", parsed)
            flash("Resume uploaded and parsed successfully!", "success")
            return redirect(url_for("recruiter.view_resumes"))

        flash("Error parsing resume. Please check file format.", "error")

    return render_template("recruiter/upload_resume.html")


@recruiter_bp.route("/view-resumes")
def view_resumes():
    """View all resumes"""
    resumes = get_user_resumes(
        session["user_id"], session.get("user_role", "recruiter")
    )
    return render_template("recruiter/view_resumes.html", resumes=resumes)


@recruiter_bp.route("/delete-resume/<int:resume_id>")
def delete_resume(resume_id):
    """Delete a resume"""
    delete_from_csv("datasets/resumes.csv", "resume_id", resume_id)
    flash("Resume deleted successfully", "success")
    return redirect(url_for("recruiter.view_resumes"))


@recruiter_bp.route("/delete-job/<int:job_id>")
def delete_job(job_id):
    """Delete a job"""
    delete_from_csv("datasets/jobs.csv", "job_id", job_id)
    flash("Job deleted successfully", "success")
    return redirect(url_for("recruiter.my_jobs"))


@recruiter_bp.route("/rank-candidates/<int:job_id>")
def rank_candidates(job_id):
    """Rank candidates for a job"""
    matcher = ATSMatcher()
    rankings = matcher.match_resumes_to_job(job_id, session["user_id"])

    if not rankings:
        flash("No resumes found to rank. Upload resumes first.", "warning")
        return redirect(url_for("recruiter.my_jobs"))

    return render_template("recruiter/rank_candidates.html", rankings=rankings)


@recruiter_bp.route("/all-rankings")
def all_rankings():
    """View all rankings"""
    rankings = get_user_rankings(
        session["user_id"], session.get("user_role", "recruiter")
    )

    if rankings:
        df = pd.DataFrame(rankings)
        if "match_percentage" in df.columns:
            df = df.sort_values("match_percentage", ascending=False)
            rankings = df.to_dict("records")

    return render_template("recruiter/all_rankings.html", rankings=rankings)


@recruiter_bp.route("/analytics")
def analytics():
    """Analytics page"""
    rankings = get_user_rankings(
        session["user_id"], session.get("user_role", "recruiter")
    )

    data = {
        "labels": [],
        "scores": [],
        "candidates": [],
        "recommendations": {
            "Excellent Match": 0,
            "Good Match": 0,
            "Average Match": 0,
            "Low Match": 0,
        },
    }

    if rankings:
        df = pd.DataFrame(rankings)
        if not df.empty and "match_percentage" in df.columns:
            top = df.nlargest(10, "match_percentage")
            data["labels"] = top["candidate_name"].tolist()
            data["scores"] = top["match_percentage"].tolist()
            data["candidates"] = top.to_dict("records")

            if "recommendation" in df.columns:
                for rec in df["recommendation"].unique():
                    if rec in data["recommendations"]:
                        data["recommendations"][rec] = len(
                            df[df["recommendation"] == rec]
                        )

    return render_template("recruiter/analytics.html", data=data)


@recruiter_bp.route("/view-applications")
def view_applications():
    """View all applications for recruiter's jobs"""
    user_id = session["user_id"]

    # Get recruiter's jobs
    jobs = get_user_jobs(user_id, session.get("user_role", "recruiter"))
    job_ids = [job["job_id"] for job in jobs] if jobs else []

    # Get all applications for recruiter's jobs
    applications = []
    if job_ids:
        applications_df = read_csv("datasets/applications.csv")
        if not applications_df.empty:
            # Filter applications for recruiter's jobs
            recruiter_apps = applications_df[applications_df["job_id"].isin(job_ids)]
            # Sort by match percentage
            recruiter_apps = recruiter_apps.sort_values(
                "match_percentage", ascending=False
            )
            applications = recruiter_apps.to_dict("records")

    return render_template(
        "recruiter/view_applications.html", applications=applications
    )


@recruiter_bp.route("/applications/<int:job_id>")
def view_job_applications(job_id):
    """View applications for a specific job"""
    applications = get_applications_by_job(job_id)
    return render_template(
        "recruiter/view_applications.html", applications=applications
    )


@recruiter_bp.route("/shortlist-application/<int:application_id>")
def shortlist_application(application_id):
    """Shortlist a candidate"""
    update_dict = {
        "status": "shortlisted",
        "reviewed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "reviewed_by": session["user_name"],
    }

    if update_csv(
        "datasets/applications.csv", "application_id", application_id, update_dict
    ):
        flash("Candidate has been shortlisted!", "success")
    else:
        flash("Error updating application", "error")

    return redirect(url_for("recruiter.view_applications"))


@recruiter_bp.route("/reject-application/<int:application_id>")
def reject_application(application_id):
    """Reject an application"""
    update_dict = {
        "status": "rejected",
        "reviewed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "reviewed_by": session["user_name"],
    }

    if update_csv(
        "datasets/applications.csv", "application_id", application_id, update_dict
    ):
        flash("Application has been rejected.", "warning")
    else:
        flash("Error updating application", "error")

    return redirect(url_for("recruiter.view_applications"))


@recruiter_bp.route("/mark-interviewed/<int:application_id>")
def mark_interviewed(application_id):
    """Mark candidate as interviewed"""
    update_dict = {
        "status": "interviewed",
        "reviewed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "reviewed_by": session["user_name"],
    }

    if update_csv(
        "datasets/applications.csv", "application_id", application_id, update_dict
    ):
        flash("Candidate marked as interviewed!", "success")
    else:
        flash("Error updating application", "error")

    return redirect(url_for("recruiter.view_applications"))


@recruiter_bp.route("/edit-resume-name/<int:resume_id>", methods=["POST"])
def edit_resume_name(resume_id):
    """Edit candidate name for a resume"""
    if not require_recruiter():
        flash("Recruiter access required!", "error")
        return redirect(url_for("auth.login"))

    new_name = request.form.get("candidate_name", "").strip()

    if not new_name:
        flash("Name cannot be empty", "error")
        return redirect(request.referrer or url_for("recruiter.view_resumes"))

    # Get the current resume
    resumes_df = read_csv("datasets/resumes.csv")
    resume = resumes_df[resumes_df["resume_id"] == resume_id]

    if resume.empty:
        flash("Resume not found", "error")
        return redirect(url_for("recruiter.view_resumes"))

    old_name = resume.iloc[0]["candidate_name"]

    # Update the name
    update_dict = {"candidate_name": new_name}
    if update_csv("datasets/resumes.csv", "resume_id", resume_id, update_dict):
        # Also update name in rankings
        update_csv(
            "datasets/rankings.csv",
            "candidate_name",
            old_name,
            {"candidate_name": new_name},
        )

        flash(f"Candidate name updated to '{new_name}' successfully!", "success")
    else:
        flash("Error updating name", "error")

    return redirect(request.referrer or url_for("recruiter.view_resumes"))
