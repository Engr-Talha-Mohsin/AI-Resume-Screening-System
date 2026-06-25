# app/routes/auth.py (Updated)
"""
Authentication Routes
Handles user registration, login, and logout with approval system
"""

from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app.services.csv_handler import get_next_id, get_user_by_email, read_csv, write_csv
from app.utils.helpers import hash_password, verify_password
from app.utils.validators import validate_email, validate_password

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    """User registration page with role selection"""
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        role = request.form.get("role", "student")  # Default to student

        # Validate inputs
        errors = []
        if not full_name:
            errors.append("Full name is required")
        if not validate_email(email):
            errors.append("Invalid email format")
        if not password:
            errors.append("Password is required")
        if password != confirm_password:
            errors.append("Passwords do not match")

        valid, msg = validate_password(password)
        if not valid:
            errors.append(msg)

        # Validate role
        if role not in ["student", "recruiter"]:
            errors.append("Invalid role selected")

        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("auth/signup.html")

        # Check if email already exists
        existing_user = get_user_by_email(email)
        if existing_user:
            flash("Email already registered", "error")
            return render_template("auth/signup.html")

        # Determine approval status
        # Students are auto-approved, recruiters need admin approval
        status = "approved" if role == "student" else "pending"

        # Create user
        user_data = {
            "user_id": get_next_id("datasets/users.csv", "user_id"),
            "full_name": full_name,
            "email": email,
            "password": hash_password(password),
            "role": role,
            "status": status,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "approved_at": (
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                if status == "approved"
                else ""
            ),
            "approved_by": "auto" if status == "approved" else "",
        }

        write_csv("datasets/users.csv", user_data)

        if role == "student":
            flash("Registration successful! Please login.", "success")
            return redirect(url_for("auth.login"))
        else:
            flash(
                "Registration submitted! Your account is pending admin approval.",
                "info",
            )
            return render_template(
                "auth/pending_approval.html", email=email, role=role.title()
            )

    return render_template("auth/signup.html")


# app/routes/auth.py - Update the login function's role-based routing section
# app/routes/auth.py - Update the login function
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """User login page with role-based routing"""
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        # Validate
        if not email or not password:
            flash("Email and password are required", "error")
            return render_template("auth/login.html")

        # Check credentials
        user = get_user_by_email(email)

        if not user:
            flash("Invalid credentials. Please check your email and password.", "error")
            return render_template("auth/login.html")

        if not verify_password(password, user["password"]):
            flash("Invalid credentials. Please check your email and password.", "error")
            return render_template("auth/login.html")

        # Check status for ALL roles
        if user["status"] == "pending":
            flash(
                "Your account is pending approval. Please wait for admin approval.",
                "warning",
            )
            return render_template(
                "auth/pending_approval.html", email=email, role=user["role"].title()
            )

        elif user["status"] == "rejected":
            flash(
                "Your account has been rejected by the admin. Please contact support for more information.",
                "error",
            )
            return render_template(
                "auth/rejected_account.html", email=email, role=user["role"].title()
            )

        # Set session for approved users
        session["user_id"] = int(user["user_id"])
        session["user_name"] = user["full_name"]
        session["user_email"] = user["email"]
        session["user_role"] = user["role"]
        session["user_status"] = user["status"]

        flash(f'Welcome back, {user["full_name"]}!', "success")

        # Role-based routing
        if user["role"] == "admin":
            return redirect(url_for("admin.admin_dashboard"))
        elif user["role"] == "student":
            return redirect(url_for("student.student_dashboard"))
        elif user["role"] == "recruiter":
            return redirect(url_for("recruiter.dashboard"))
        else:
            return redirect(url_for("main.index"))

    return render_template("auth/login.html")


@auth_bp.route("/logout")
def logout():
    """User logout"""
    session.clear()
    flash("Logged out successfully", "success")
    return redirect(url_for("main.index"))


@auth_bp.route("/check-status")
def check_status():
    """Check approval status (for pending users)"""
    email = request.args.get("email", "")
    if email:
        user = get_user_by_email(email)
        if user:
            return {"status": user["status"], "role": user["role"]}
    return {"status": "not_found"}
