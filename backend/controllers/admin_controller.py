from flask import render_template, redirect, url_for, flash, request
from flask_login import current_user
from db.database import db
from models.user import User
from models.trek import Trek
from models.booking import Booking
from models.activity_log import ActivityLog
from middlewares.auth_middleware import log_activity

def admin_dashboard():
    total_treks = Trek.query.count()
    total_users = User.query.filter_by(role="trekker").count()
    total_staff = User.query.filter_by(role="staff").count()
    total_bookings = Booking.query.count()
    pending_staff = User.query.filter_by(role="staff", status="pending").count()
    open_treks = Trek.query.filter_by(status="Open").count()
    recent_activity = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(10).all()
    pending_staff_list = User.query.filter_by(role="staff", status="pending").all()
    return render_template("admin_dash.html",
                           total_treks=total_treks, total_users=total_users,
                           total_staff=total_staff, total_bookings=total_bookings,
                           pending_staff=pending_staff, open_treks=open_treks,
                           recent_activity=recent_activity,
                           pending_staff_list=pending_staff_list)

def admin_treks():
    search = request.args.get("search", "")
    query = Trek.query
    if search:
        query = query.filter(
            Trek.name.ilike(f"%{search}%") | Trek.location.ilike(f"%{search}%")
        )
    treks = query.order_by(Trek.created_at.desc()).all()
    staff_list = User.query.filter_by(role="staff", status="active").all()
    return render_template("admin_treks.html", treks=treks,
                           staff_list=staff_list, search=search)

def admin_trek_new():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        location = request.form.get("location", "").strip()
        difficulty = request.form.get("difficulty", "")
        start_date = request.form.get("start_date", "")
        end_date = request.form.get("end_date", "")
        description = request.form.get("description", "").strip()
        price = request.form.get("price", "")

        errors = []
        if not name:
            errors.append("Trek name is required.")
        if not location:
            errors.append("Location is required.")
        if difficulty not in ("Easy", "Moderate", "Hard"):
            errors.append("Invalid difficulty.")
        try:
            duration_days = int(request.form.get("duration_days", 0))
            total_slots = int(request.form.get("total_slots", 0))
            if duration_days < 1 or total_slots < 1:
                raise ValueError
        except (ValueError, TypeError):
            errors.append("Duration and slots must be positive integers.")
            duration_days = total_slots = 0

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("trek_form.html", action="New", trek=request.form)

        trek = Trek(
            name=name, location=location, difficulty=difficulty,
            duration_days=duration_days, total_slots=total_slots,
            available_slots=total_slots, start_date=start_date,
            end_date=end_date, description=description or None,
            price=float(price) if price else None,
        )
        db.session.add(trek)
        log_activity("trek_update", f"Admin created trek: {name}", current_user)
        db.session.commit()
        flash(f"Trek '{name}' created successfully.", "success")
        return redirect(url_for("admin_treks"))
    return render_template("trek_form.html", action="New", trek=None)

def admin_trek_edit(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    if request.method == "POST":
        trek.name = request.form.get("name", trek.name).strip()
        trek.location = request.form.get("location", trek.location).strip()
        trek.difficulty = request.form.get("difficulty", trek.difficulty)
        trek.duration_days = int(request.form.get("duration_days", trek.duration_days))
        trek.total_slots = int(request.form.get("total_slots", trek.total_slots))
        trek.available_slots = int(request.form.get("available_slots", trek.available_slots))
        trek.start_date = request.form.get("start_date", trek.start_date)
        trek.end_date = request.form.get("end_date", trek.end_date)
        trek.description = request.form.get("description", "").strip() or None
        price = request.form.get("price", "")
        trek.price = float(price) if price else None
        trek.status = request.form.get("status", trek.status)
        log_activity("trek_update", f"Admin updated trek: {trek.name}", current_user)
        db.session.commit()
        flash(f"Trek '{trek.name}' updated.", "success")
        return redirect(url_for("admin_treks"))
    return render_template("trek_form.html", action="Edit", trek=trek)

def admin_trek_delete(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    name = trek.name
    Booking.query.filter_by(trek_id=trek_id).delete()
    db.session.delete(trek)
    log_activity("trek_update", f"Admin deleted trek: {name}", current_user)
    db.session.commit()
    flash(f"Trek '{name}' deleted.", "success")
    return redirect(url_for("admin_treks"))

def admin_assign_staff(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    staff_id = request.form.get("staff_id", "")
    trek.assigned_staff_id = int(staff_id) if staff_id else None
    if trek.status == "Pending" and trek.assigned_staff_id:
        trek.status = "Approved"
    log_activity("trek_update", f"Staff assigned to trek: {trek.name}", current_user)
    db.session.commit()
    flash("Staff assignment updated.", "success")
    return redirect(url_for("admin_treks"))

def admin_trek_approve(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    trek.status = "Open"
    log_activity("trek_update", f"Admin opened trek: {trek.name}", current_user)
    db.session.commit()
    flash(f"Trek '{trek.name}' is now Open.", "success")
    return redirect(url_for("admin_treks"))

def admin_users():
    search = request.args.get("search", "")
    query = User.query.filter_by(role="trekker")
    if search:
        query = query.filter(
            User.name.ilike(f"%{search}%") | User.email.ilike(f"%{search}%")
        )
    users = query.order_by(User.created_at.desc()).all()
    return render_template("admin_users.html", users=users, search=search)

def admin_user_blacklist(user_id):
    user = User.query.get_or_404(user_id)
    if user.is_admin:
        flash("Cannot blacklist an admin.", "danger")
        return redirect(url_for("admin_users"))
    user.status = "blacklisted" if user.status == "active" else "active"
    action = "blacklisted" if user.status == "blacklisted" else "reactivated"
    log_activity("trek_update", f"Admin {action} user: {user.name}", current_user)
    db.session.commit()
    flash(f"User '{user.name}' has been {action}.", "success")
    return redirect(url_for("admin_users"))

def admin_staff():
    search = request.args.get("search", "")
    status_filter = request.args.get("status", "")
    query = User.query.filter_by(role="staff")
    if search:
        query = query.filter(
            User.name.ilike(f"%{search}%") | User.email.ilike(f"%{search}%")
        )
    if status_filter:
        query = query.filter_by(status=status_filter)
    staff_list = query.order_by(User.created_at.desc()).all()
    return render_template("admin_staff.html", staff_list=staff_list,
                           search=search, status_filter=status_filter)

def admin_staff_approve(staff_id):
    staff = User.query.get_or_404(staff_id)
    staff.status = "active"
    log_activity("staff_approval", f"Admin approved staff: {staff.name}", current_user)
    db.session.commit()
    flash(f"Staff '{staff.name}' approved.", "success")
    return redirect(url_for("admin_staff"))

def admin_staff_blacklist(staff_id):
    staff = User.query.get_or_404(staff_id)
    staff.status = "blacklisted" if staff.status != "blacklisted" else "active"
    action = "blacklisted" if staff.status == "blacklisted" else "reactivated"
    log_activity("staff_approval", f"Admin {action} staff: {staff.name}", current_user)
    db.session.commit()
    flash(f"Staff '{staff.name}' has been {action}.", "success")
    return redirect(url_for("admin_staff"))

def admin_bookings():
    search = request.args.get("search", "")
    query = Booking.query.join(Trek).join(User)
    if search:
        query = query.filter(
            User.name.ilike(f"%{search}%") | Trek.name.ilike(f"%{search}%")
        )
    bookings = query.order_by(Booking.created_at.desc()).all()
    return render_template("admin_bookings.html", bookings=bookings, search=search)
