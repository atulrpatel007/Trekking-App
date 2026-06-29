from flask_login import login_required
from controllers.auth_controller import login, register, logout, dashboard

def register_auth_routes(app):
    app.add_url_rule("/login", "login", login, methods=["GET", "POST"])
    app.add_url_rule("/register", "register", register, methods=["GET", "POST"])
    app.add_url_rule("/logout", "logout", login_required(logout))
    app.add_url_rule("/dashboard", "dashboard", login_required(dashboard))
