from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import current_user
from db.database import db
from models.trek import Trek
from models.booking import Booking
from middlewares.auth_middleware import log_activity

def trekker_dashboard():
    my_bookings = (Booking.query
                   .filter_by(user_id=current_user.id)
                   .order_by(Booking.created_at.desc())
                   .limit(5).all())
    open_treks = Trek.query.filter_by(status="Open").order_by(Trek.start_date).limit(6).all()
    return render_template("user_dash.html",
                           my_bookings=my_bookings, open_treks=open_treks)

def trekker_treks():
    difficulty = request.args.get("difficulty", "")
    location = request.args.get("location", "")
    search = request.args.get("search", "")
    query = Trek.query.filter(Trek.status.in_(["Open", "Approved"]))
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
    if location:
        query = query.filter(Trek.location.ilike(f"%{location}%"))
    if search:
        query = query.filter(Trek.name.ilike(f"%{search}%"))
    treks = query.order_by(Trek.start_date).all()
    booked_ids = {b.trek_id for b in
                  Booking.query.filter_by(user_id=current_user.id, status="Booked").all()}
    return render_template("treks.html", treks=treks, booked_ids=booked_ids,
                           difficulty=difficulty, location=location, search=search)

def trekker_trek_detail(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    already_booked = Booking.query.filter_by(
        user_id=current_user.id, trek_id=trek_id, status="Booked"
    ).first() is not None
    return render_template("view_trek.html", trek=trek, already_booked=already_booked)

def trekker_book_trek(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    if trek.status != "Open":
        flash("This trek is not open for booking.", "danger")
        return redirect(url_for("trekker_trek_detail", trek_id=trek_id))
    if trek.available_slots <= 0:
        flash("No slots available for this trek.", "danger")
        return redirect(url_for("trekker_trek_detail", trek_id=trek_id))
    existing = Booking.query.filter_by(
        user_id=current_user.id, trek_id=trek_id, status="Booked"
    ).first()
    if existing:
        flash("You have already booked this trek.", "warning")
        return redirect(url_for("trekker_trek_detail", trek_id=trek_id))
    booking = Booking(user_id=current_user.id, trek_id=trek_id)
    trek.available_slots -= 1
    db.session.add(booking)
    log_activity("booking", f"{current_user.name} booked trek: {trek.name}", current_user)
    db.session.commit()
    flash(f"Successfully booked '{trek.name}'!", "success")
    return redirect(url_for("trekker_bookings"))

def trekker_bookings():
    bookings = (Booking.query
                .filter_by(user_id=current_user.id)
                .order_by(Booking.created_at.desc()).all())
    return render_template("my_bookings.html", bookings=bookings)

def trekker_cancel_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id:
        abort(403)
    if booking.status != "Booked":
        flash("This booking cannot be cancelled.", "warning")
        return redirect(url_for("trekker_bookings"))
    booking.status = "Cancelled"
    trek = Trek.query.get(booking.trek_id)
    if trek and trek.status == "Open":
        trek.available_slots += 1
    log_activity("booking",
                 f"{current_user.name} cancelled trek: {trek.name if trek else ''}",
                 current_user)
    db.session.commit()
    flash("Booking cancelled.", "info")
    return redirect(url_for("trekker_bookings"))

def trekker_profile():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        if len(name) < 2:
            flash("Name must be at least 2 characters.", "danger")
        else:
            current_user.name = name
            current_user.phone = phone or None
            db.session.commit()
            flash("Profile updated.", "success")
    return render_template("profile.html")
