from flask_login import login_required
from middlewares.auth_middleware import admin_required
from controllers.admin_controller import (
    admin_dashboard, admin_treks, admin_trek_new, admin_trek_edit,
    admin_trek_delete, admin_assign_staff, admin_trek_approve,
    admin_users, admin_user_blacklist, admin_staff, admin_staff_approve,
    admin_staff_blacklist, admin_bookings
)

def register_admin_routes(app):
    # Helper to apply auth middlewares
    def admin_route(func):
        return login_required(admin_required(func))

    app.add_url_rule("/admin/dashboard", "admin_dashboard", admin_route(admin_dashboard))
    app.add_url_rule("/admin/treks", "admin_treks", admin_route(admin_treks))
    app.add_url_rule("/admin/treks/new", "admin_trek_new", admin_route(admin_trek_new), methods=["GET", "POST"])
    app.add_url_rule("/admin/treks/<int:trek_id>/edit", "admin_trek_edit", admin_route(admin_trek_edit), methods=["GET", "POST"])
    app.add_url_rule("/admin/treks/<int:trek_id>/delete", "admin_trek_delete", admin_route(admin_trek_delete), methods=["POST"])
    app.add_url_rule("/admin/treks/<int:trek_id>/assign", "admin_assign_staff", admin_route(admin_assign_staff), methods=["POST"])
    app.add_url_rule("/admin/treks/<int:trek_id>/approve", "admin_trek_approve", admin_route(admin_trek_approve), methods=["POST"])
    app.add_url_rule("/admin/users", "admin_users", admin_route(admin_users))
    app.add_url_rule("/admin/users/<int:user_id>/blacklist", "admin_user_blacklist", admin_route(admin_user_blacklist), methods=["POST"])
    app.add_url_rule("/admin/staff", "admin_staff", admin_route(admin_staff))
    app.add_url_rule("/admin/staff/<int:staff_id>/approve", "admin_staff_approve", admin_route(admin_staff_approve), methods=["POST"])
    app.add_url_rule("/admin/staff/<int:staff_id>/blacklist", "admin_staff_blacklist", admin_route(admin_staff_blacklist), methods=["POST"])
    app.add_url_rule("/admin/bookings", "admin_bookings", admin_route(admin_bookings))
