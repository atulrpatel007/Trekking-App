from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user
from db.database import db
from models.user import User
from middlewares.auth_middleware import log_activity

def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            if user.status == "blacklisted":
                flash("Your account has been blacklisted. Contact admin.", "danger")
                return redirect(url_for("login"))
            login_user(user)
            next_page = request.args.get("next")
            return redirect(next_page or url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        role = request.form.get("role", "trekker")
        phone = request.form.get("phone", "").strip()

        errors = []
        if not name or len(name) < 2:
            errors.append("Name must be at least 2 characters.")
        if not email:
            errors.append("Email is required.")
        if User.query.filter_by(email=email).first():
            errors.append("Email is already registered.")
        if len(password) < 6:
            errors.append("Password must be at least 6 characters.")
        if password != confirm:
            errors.append("Passwords do not match.")
        if role not in ("trekker", "staff"):
            errors.append("Invalid role selected.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("register.html",
                                   name=name, email=email, role=role, phone=phone)

        status = "pending" if role == "staff" else "active"
        user = User(name=name, email=email, role=role, status=status, phone=phone or None)
        user.set_password(password)
        db.session.add(user)
        log_activity("registration", f"New {role} registered: {name}", user)
        db.session.commit()

        if role == "staff":
            flash("Registration successful! Awaiting admin approval before you can log in.", "info")
            return redirect(url_for("login"))
        login_user(user)
        flash(f"Welcome, {name}!", "success")
        return redirect(url_for("dashboard"))
    return render_template("register.html")

def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))

def dashboard():
    if current_user.is_admin:
        return redirect(url_for("admin_dashboard"))
    if current_user.is_staff:
        if current_user.status == "pending":
            flash("Your account is awaiting admin approval.", "warning")
            return render_template("pending.html")
        if current_user.status == "blacklisted":
            logout_user()
            flash("Your account has been blacklisted.", "danger")
            return redirect(url_for("login"))
        return redirect(url_for("staff_dashboard"))
    return redirect(url_for("trekker_dashboard"))
