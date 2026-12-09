import re
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db
from app.models.user import User, Notification
from app.utils.helpers import login_required, get_current_user

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        enrollment_no = request.form.get("enrollment_no", "").strip().upper()
        if not re.match(r'^0301[A-Z]{2}\d{2}(1\d{3}|3D\d{2})$', enrollment_no.upper()):
            flash('Access Restricted: Only valid Rewa Engineering College (0301) enrollment numbers can register.', 'danger')
            return redirect(request.url)
        branch = request.form.get("branch", "").strip()
        year = request.form.get("year", 1)
        password = request.form.get("password", "")

        if User.query.filter_by(enrollment_no=enrollment_no).first():
            flash("Enrollment number already registered!", "danger")
            return redirect(url_for("auth.register"))

        role = "admin" if User.query.count() == 0 else request.form.get("role", "student")
        user = User(
            name=name,
            enrollment_no=enrollment_no,
            branch=branch,
            year=int(year),
            role=role,
            password_hash=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()
        flash("Registration successful! Please login.", "success")
        return redirect(url_for("auth.login"))
    return render_template("auth/register.html")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        enrollment_no = request.form.get("enrollment_no", "").strip().upper()
        password = request.form.get("password", "")
        user = User.query.filter_by(enrollment_no=enrollment_no).first()

        if user and check_password_hash(user.password_hash, password):
            session["user_id"] = user.id
            session["role"] = user.role
            flash(f"Welcome back, {user.name}!", "success")
            return redirect(url_for("feed.index"))
        flash("Invalid Enrollment Number or Password.", "danger")
    return render_template("auth/login.html")

@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for("auth.login"))

@auth_bp.route("/profile")
@login_required
def profile():
    user = get_current_user()
    notifications = Notification.query.filter_by(user_id=user.id).order_by(Notification.created_at.desc()).limit(10).all()
    for n in notifications:
        n.is_read = True
    db.session.commit()
    return render_template("auth/profile.html", user=user, notifications=notifications)
