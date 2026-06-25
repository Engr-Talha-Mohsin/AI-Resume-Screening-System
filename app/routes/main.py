# app/routes/main.py
"""
Main Application Routes
Handles dashboard, landing page, and analytics with user-specific data
Routes to appropriate dashboards based on user role
"""

import pandas as pd
from flask import Blueprint, flash, redirect, render_template, session, url_for

from app.services.csv_handler import (
    get_user_jobs,
    get_user_rankings,
    get_user_resumes,
    get_user_stats,
    read_csv,
)
from app.services.matcher import ATSMatcher

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    """Landing page"""
    return render_template("index.html")


@main_bp.route("/dashboard")
def dashboard():
    """Route to appropriate dashboard based on user role"""
    if "user_id" not in session:
        flash("Please login to access dashboard", "error")
        return redirect(url_for("auth.login"))

    user_role = session.get("user_role", "")

    # Route to correct dashboard based on role
    if user_role == "admin":
        return redirect(url_for("admin.admin_dashboard"))
    elif user_role == "student":
        return redirect(url_for("student.student_dashboard"))
    elif user_role == "recruiter":
        return redirect(url_for("recruiter.dashboard"))
    else:
        # Fallback
        flash("Invalid user role", "error")
        return redirect(url_for("auth.login"))


@main_bp.route("/analytics")
def analytics():
    """Route to appropriate analytics based on user role"""
    if "user_id" not in session:
        flash("Please login to access analytics", "error")
        return redirect(url_for("auth.login"))

    user_role = session.get("user_role", "")

    # Route to correct analytics based on role
    if user_role == "admin":
        return redirect(url_for("admin.admin_dashboard"))
    elif user_role == "student":
        return redirect(url_for("student.student_dashboard"))
    elif user_role == "recruiter":
        return redirect(url_for("recruiter.analytics"))
    else:
        flash("Invalid user role", "error")
        return redirect(url_for("auth.login"))


@main_bp.route("/privacy")
def privacy():
    """Privacy Policy page"""
    return render_template("privacy.html")


@main_bp.route("/terms")
def terms():
    """Terms of Service page"""
    return render_template("terms.html")
