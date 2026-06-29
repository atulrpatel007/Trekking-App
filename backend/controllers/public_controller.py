from flask import render_template, request
from flask_login import current_user
from models.trek import Trek
from models.booking import Booking

def index():
    difficulty = request.args.get("difficulty", "")
    location = request.args.get("location", "")
    search = request.args.get("search", "")
    query = Trek.query.filter_by(status="Open")
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
    if location:
        query = query.filter(Trek.location.ilike(f"%{location}%"))
    if search:
        query = query.filter(Trek.name.ilike(f"%{search}%"))
    treks = query.order_by(Trek.start_date).all()
    return render_template("index.html", treks=treks,
                           difficulty=difficulty, location=location, search=search)

def trek_detail_public(trek_id):
    trek = Trek.query.get_or_404(trek_id)
    already_booked = False
    if current_user.is_authenticated and current_user.is_trekker:
        already_booked = Booking.query.filter_by(
            user_id=current_user.id, trek_id=trek_id, status="Booked"
        ).first() is not None
    return render_template("view_trek.html", trek=trek, already_booked=already_booked)
