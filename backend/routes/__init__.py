from flask import render_template
from routes.public_routes import register_public_routes
from routes.auth_routes import register_auth_routes
from routes.admin_routes import register_admin_routes
from routes.staff_routes import register_staff_routes
from routes.trekker_routes import register_trekker_routes

def register_routes(app):
    register_public_routes(app)
    register_auth_routes(app)
    register_admin_routes(app)
    register_staff_routes(app)
    register_trekker_routes(app)

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404
