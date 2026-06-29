from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import current_user
from db.database import db
from models.trek import Trek
from models.booking import Booking
from middlewares.auth_middleware import log_activity

def staff_dashboard():
    treks = Trek.query.filter_by(assigned_staff_id=current_user.id).all()
    trek_data = []
    for t in treks:
        count = Booking.query.filter_by(trek_id=t.id, status="Booked").count()
        trek_data.append({"trek": t, "booked": count})
    return render_template("staff_dash.html", trek_data=trek_data)

def staff_trek_detail(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    if trek.assigned_staff_id != current_user.id:
        abort(403)
    bookings = Booking.query.filter_by(trek_id=trek_id).all()
    return render_template("staff_trek.html", trek=trek, bookings=bookings)

def staff_trek_update(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    if trek.assigned_staff_id != current_user.id:
        abort(403)
    slots = request.form.get("available_slots")
    status = request.form.get("status")
    if slots is not None:
        try:
            trek.available_slots = max(0, int(slots))
        except ValueError:
            pass
    if status in ("Open", "Closed", "Completed"):
        trek.status = status
    log_activity("trek_update", f"Staff updated trek: {trek.name}", current_user)
    db.session.commit()
    flash("Trek updated.", "success")
    return redirect(url_for("staff_trek_detail", trek_id=trek_id))
