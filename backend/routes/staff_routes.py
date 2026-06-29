from flask_login import login_required
from middlewares.auth_middleware import staff_required
from controllers.staff_controller import staff_dashboard, staff_trek_detail, staff_trek_update

def register_staff_routes(app):
    def staff_route(func):
        return login_required(staff_required(func))

    app.add_url_rule("/staff/dashboard", "staff_dashboard", staff_route(staff_dashboard))
    app.add_url_rule("/staff/treks/<int:trek_id>", "staff_trek_detail", staff_route(staff_trek_detail))
    app.add_url_rule("/staff/treks/<int:trek_id>/update", "staff_trek_update", staff_route(staff_trek_update), methods=["POST"])
