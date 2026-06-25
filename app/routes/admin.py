# app/routes/admin.py
"""
Admin Routes
Handles admin dashboard, user management, and approval system
"""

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

from app.services.csv_handler import (
    delete_from_csv,
    get_approved_recruiters,
    get_pending_users,
    get_user_by_id,
    read_csv,
    update_csv,
    write_csv,
)

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def require_admin():
    """Check if user is admin"""
    if "user_id" not in session or session.get("user_role") != "admin":
        return False
    return True


@admin_bp.before_request
def check_admin():
    """Check admin access for all admin routes"""
    if not require_admin():
        flash("Admin access required! Please login as admin.", "error")
        return redirect(url_for("auth.login"))


@admin_bp.route("/dashboard")
def admin_dashboard():
    """Admin dashboard with system overview"""
    if not require_admin():
        return redirect(url_for("auth.login"))

    # Get statistics
    users_df = read_csv("datasets/users.csv")
    jobs_df = read_csv("datasets/jobs.csv")
    resumes_df = read_csv("datasets/resumes.csv")
    rankings_df = read_csv("datasets/rankings.csv")
    applications_df = read_csv("datasets/applications.csv")

    # Calculate stats
    total_users = len(users_df) if not users_df.empty else 0
    total_recruiters = (
        len(users_df[users_df["role"] == "recruiter"]) if not users_df.empty else 0
    )
    total_students = (
        len(users_df[users_df["role"] == "student"]) if not users_df.empty else 0
    )
    pending_approvals = (
        len(users_df[users_df["status"] == "pending"]) if not users_df.empty else 0
    )

    total_jobs = len(jobs_df) if not jobs_df.empty else 0
    active_jobs = (
        len(jobs_df[jobs_df["status"] == "active"]) if not jobs_df.empty else 0
    )

    total_resumes = len(resumes_df) if not resumes_df.empty else 0
    total_applications = len(applications_df) if not applications_df.empty else 0

    stats = {
        "total_users": total_users,
        "total_recruiters": total_recruiters,
        "total_students": total_students,
        "pending_approvals": pending_approvals,
        "total_jobs": total_jobs,
        "active_jobs": active_jobs,
        "total_resumes": total_resumes,
        "total_applications": total_applications,
        "total_rankings": len(rankings_df) if not rankings_df.empty else 0,
    }

    # Get recent activities
    recent_users = users_df.tail(5).to_dict("records") if not users_df.empty else []
    recent_jobs = jobs_df.tail(5).to_dict("records") if not jobs_df.empty else []

    return render_template(
        "admin/admin_dashboard.html",
        stats=stats,
        recent_users=recent_users,
        recent_jobs=recent_jobs,
    )


@admin_bp.route("/pending-approvals")
def pending_approvals():
    """View pending user approvals"""
    if not require_admin():
        return redirect(url_for("auth.login"))

    pending_users = get_pending_users()
    pending_count = len(pending_users)
    return render_template(
        "admin/pending_approvals.html",
        pending_users=pending_users,
        pending_count=pending_count,
    )


@admin_bp.route("/approve-user/<int:user_id>")
def approve_user(user_id):
    """Approve a user"""
    if not require_admin():
        return redirect(url_for("auth.login"))

    update_dict = {
        "status": "approved",
        "approved_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "approved_by": session["user_name"],
    }

    if update_csv("datasets/users.csv", "user_id", user_id, update_dict):
        user = get_user_by_id(user_id)
        if user:
            flash(f'User {user["full_name"]} has been approved!', "success")
        else:
            flash("User approved successfully!", "success")
    else:
        flash("Error approving user", "error")

    return redirect(url_for("admin.pending_approvals"))


@admin_bp.route("/reject-user/<int:user_id>")
def reject_user(user_id):
    """Reject a user"""
    if not require_admin():
        return redirect(url_for("auth.login"))

    update_dict = {
        "status": "rejected",
        "approved_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "approved_by": session["user_name"],
    }

    if update_csv("datasets/users.csv", "user_id", user_id, update_dict):
        user = get_user_by_id(user_id)
        if user:
            flash(f'User {user["full_name"]} has been rejected', "warning")
        else:
            flash("User rejected", "warning")
    else:
        flash("Error rejecting user", "error")

    return redirect(url_for("admin.pending_approvals"))


@admin_bp.route("/manage-users")
def manage_users():
    """Manage all users"""
    if not require_admin():
        return redirect(url_for("auth.login"))

    users_df = read_csv("datasets/users.csv")
    users = users_df.to_dict("records") if not users_df.empty else []

    return render_template("admin/manage_users.html", users=users)


@admin_bp.route("/manage-jobs")
def manage_jobs():
    """Manage all jobs"""
    if not require_admin():
        return redirect(url_for("auth.login"))

    jobs_df = read_csv("datasets/jobs.csv")
    jobs = jobs_df.to_dict("records") if not jobs_df.empty else []

    return render_template("admin/manage_jobs.html", jobs=jobs)


@admin_bp.route("/toggle-job-status/<int:job_id>")
def toggle_job_status(job_id):
    """Toggle job active/inactive status"""
    if not require_admin():
        return redirect(url_for("auth.login"))

    jobs_df = read_csv("datasets/jobs.csv")
    job = jobs_df[jobs_df["job_id"] == job_id]

    if not job.empty:
        current_status = job.iloc[0].get("status", "active")
        new_status = "inactive" if current_status == "active" else "active"
        update_csv("datasets/jobs.csv", "job_id", job_id, {"status": new_status})
        flash(f"Job status changed to {new_status}", "success")

    return redirect(url_for("admin.manage_jobs"))


@admin_bp.route("/delete-user/<int:user_id>")
def delete_user(user_id):
    """Delete a user"""
    if not require_admin():
        return redirect(url_for("auth.login"))

    user = get_user_by_id(user_id)
    if user and user.get("role") == "admin":
        flash("Cannot delete admin users!", "error")
        return redirect(url_for("admin.manage_users"))

    if delete_from_csv("datasets/users.csv", "user_id", user_id):
        flash("User deleted successfully", "success")
    else:
        flash("Error deleting user", "error")

    return redirect(url_for("admin.manage_users"))


@admin_bp.route("/system-logs")
def system_logs():
    """View system logs"""
    if not require_admin():
        return redirect(url_for("auth.login"))

    users_df = read_csv("datasets/users.csv")
    jobs_df = read_csv("datasets/jobs.csv")

    logs = []

    if not users_df.empty:
        for _, user in users_df.iterrows():
            logs.append(
                {
                    "timestamp": str(user.get("created_at", "")),
                    "action": "User Registration",
                    "details": f"{user.get('full_name', 'Unknown')} registered as {user.get('role', 'unknown')}",
                    "status": str(user.get("status", "unknown")),
                }
            )

    if not jobs_df.empty:
        for _, job in jobs_df.iterrows():
            logs.append(
                {
                    "timestamp": str(job.get("created_at", "")),
                    "action": "Job Posted",
                    "details": f"Job: {job.get('job_title', 'Unknown')}",
                    "status": str(job.get("status", "active")),
                }
            )

    logs.sort(key=lambda x: x["timestamp"], reverse=True)

    return render_template("admin/system_logs.html", logs=logs[:50])


# Add this to app/routes/admin.py (before the end of the file)


# Add this route to app/routes/admin.py
@admin_bp.route("/analytics")
def analytics():
    """System analytics dashboard with REAL data"""
    if not require_admin():
        return redirect(url_for("auth.login"))

    # Get REAL data from CSV files
    users_df = read_csv("datasets/users.csv")
    jobs_df = read_csv("datasets/jobs.csv")
    resumes_df = read_csv("datasets/resumes.csv")
    rankings_df = read_csv("datasets/rankings.csv")
    applications_df = read_csv("datasets/applications.csv")

    # Count real users by role
    total_users = len(users_df) if not users_df.empty else 0
    total_recruiters = (
        len(users_df[users_df["role"] == "recruiter"]) if not users_df.empty else 0
    )
    total_students = (
        len(users_df[users_df["role"] == "student"]) if not users_df.empty else 0
    )
    total_admins = (
        len(users_df[users_df["role"] == "admin"]) if not users_df.empty else 0
    )

    # Count real jobs
    total_jobs = len(jobs_df) if not jobs_df.empty else 0
    active_jobs = (
        len(jobs_df[jobs_df["status"] == "active"])
        if not jobs_df.empty and "status" in jobs_df.columns
        else 0
    )

    # Count real resumes
    total_resumes = len(resumes_df) if not resumes_df.empty else 0

    # Count real rankings
    total_rankings = len(rankings_df) if not rankings_df.empty else 0

    # Count real applications
    total_applications = len(applications_df) if not applications_df.empty else 0

    # Calculate average match score from REAL rankings
    avg_match_score = 0
    if not rankings_df.empty and "match_percentage" in rankings_df.columns:
        avg_match_score = round(rankings_df["match_percentage"].mean(), 1)

    # Calculate real match score distribution
    match_distribution = {
        "0-25%": 0,
        "26-50%": 0,
        "51-65%": 0,
        "66-80%": 0,
        "81-100%": 0,
    }
    if not rankings_df.empty and "match_percentage" in rankings_df.columns:
        for score in rankings_df["match_percentage"]:
            if score <= 25:
                match_distribution["0-25%"] += 1
            elif score <= 50:
                match_distribution["26-50%"] += 1
            elif score <= 65:
                match_distribution["51-65%"] += 1
            elif score <= 80:
                match_distribution["66-80%"] += 1
            else:
                match_distribution["81-100%"] += 1

    # Count recommendation distribution from REAL data
    recommendation_dist = {
        "Excellent Match": 0,
        "Good Match": 0,
        "Average Match": 0,
        "Low Match": 0,
    }
    if not rankings_df.empty and "recommendation" in rankings_df.columns:
        for rec in rankings_df["recommendation"]:
            if rec in recommendation_dist:
                recommendation_dist[rec] += 1

    # Get REAL monthly registration data
    month_labels = [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ]
    student_monthly = [0] * 12
    recruiter_monthly = [0] * 12

    if not users_df.empty and "created_at" in users_df.columns:
        for _, user in users_df.iterrows():
            created = str(user.get("created_at", ""))
            if created and len(created) >= 7:
                try:
                    month_idx = int(created[5:7]) - 1  # Extract month number
                    if 0 <= month_idx < 12:
                        if user.get("role") == "student":
                            student_monthly[month_idx] += 1
                        elif user.get("role") == "recruiter":
                            recruiter_monthly[month_idx] += 1
                except:
                    pass

    # Get only months that have data or current month
    current_month = datetime.now().month
    display_months = month_labels[:current_month]
    display_students = student_monthly[:current_month]
    display_recruiters = recruiter_monthly[:current_month]

    analytics = {
        "total_users": total_users,
        "total_recruiters": total_recruiters,
        "total_students": total_students,
        "total_admins": total_admins,
        "total_jobs": total_jobs,
        "active_jobs": active_jobs,
        "total_resumes": total_resumes,
        "total_applications": total_applications,
        "total_rankings": total_rankings,
        "avg_match_score": avg_match_score,
        "chart_labels": display_months,
        "student_data": display_students,
        "recruiter_data": display_recruiters,
        "match_distribution_labels": list(match_distribution.keys()),
        "match_distribution_data": list(match_distribution.values()),
        "recommendation_labels": list(recommendation_dist.keys()),
        "recommendation_data": list(recommendation_dist.values()),
    }

    return render_template("admin/analytics.html", analytics=analytics)


# app/routes/admin.py
# Add these routes to your existing admin.py file


@admin_bp.route("/manage-resumes")
def manage_resumes():
    """Manage all resumes"""
    if not require_admin():
        return redirect(url_for("auth.login"))

    resumes_df = read_csv("datasets/resumes.csv")
    resumes = resumes_df.to_dict("records") if not resumes_df.empty else []

    return render_template("admin/manage_resumes.html", resumes=resumes)


@admin_bp.route("/manage-rankings")
def manage_rankings():
    """Manage all rankings"""
    if not require_admin():
        return redirect(url_for("auth.login"))

    rankings_df = read_csv("datasets/rankings.csv")

    # Sort by match percentage
    if not rankings_df.empty and "match_percentage" in rankings_df.columns:
        rankings_df = rankings_df.sort_values("match_percentage", ascending=False)

    rankings = rankings_df.to_dict("records") if not rankings_df.empty else []

    return render_template("admin/manage_rankings.html", rankings=rankings)
