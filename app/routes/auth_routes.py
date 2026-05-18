from flask import Blueprint
from flask_login import login_required, current_user
from flask import render_template, redirect, url_for
from app.controllers.auth_controller import AuthController

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("auth.dashboard"))
    return render_template("home.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    return AuthController.login()


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    return AuthController.register()


@auth_bp.route("/logout")
@login_required
def logout():
    return AuthController.logout()


@auth_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")