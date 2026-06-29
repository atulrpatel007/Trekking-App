from flask_login import login_required
from middlewares.auth_middleware import trekker_required
from controllers.trekker_controller import (
    trekker_dashboard, trekker_treks, trekker_trek_detail,
    trekker_book_trek, trekker_bookings, trekker_cancel_booking,
    trekker_profile
)

def register_trekker_routes(app):
    def trekker_route(func):
        return login_required(trekker_required(func))

    app.add_url_rule("/trekker/dashboard", "trekker_dashboard", trekker_route(trekker_dashboard))
    app.add_url_rule("/trekker/treks", "trekker_treks", trekker_route(trekker_treks))
    app.add_url_rule("/trekker/treks/<int:trek_id>", "trekker_trek_detail", trekker_route(trekker_trek_detail))
    app.add_url_rule("/trekker/treks/<int:trek_id>/book", "trekker_book_trek", trekker_route(trekker_book_trek), methods=["POST"])
    app.add_url_rule("/trekker/bookings", "trekker_bookings", trekker_route(trekker_bookings))
    app.add_url_rule("/trekker/bookings/<int:booking_id>/cancel", "trekker_cancel_booking", trekker_route(trekker_cancel_booking), methods=["POST"])
    app.add_url_rule("/trekker/profile", "trekker_profile", trekker_route(trekker_profile), methods=["GET", "POST"])
