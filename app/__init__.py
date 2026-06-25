# app/__init__.py
"""
Flask Application Factory
Initializes and configures the Flask application
"""

import os

from flask import Flask, render_template

from app.config import Config


def create_app():
    """Create and configure the Flask application"""
    app = Flask(__name__)
    app.config.from_object(Config)
    app.secret_key = Config.SECRET_KEY

    # Ensure dataset directories exist
    os.makedirs("datasets/uploaded_resumes", exist_ok=True)
    os.makedirs("app/static/uploads", exist_ok=True)

    # Initialize datasets
    from app.services.csv_handler import initialize_datasets

    initialize_datasets()

    # Register blueprints
    from app.routes.admin import admin_bp
    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.recruiter import recruiter_bp
    from app.routes.resume import resume_bp
    from app.routes.student import student_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(resume_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(recruiter_bp)

    # Register error handlers
    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template("errors/500.html"), 500

    return app
