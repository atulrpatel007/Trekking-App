from functools import wraps
from flask import redirect, url_for, flash, abort
from flask_login import LoginManager, current_user
from db.database import db
from models.user import User
from models.activity_log import ActivityLog

login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.login_message = "Please log in to access this page."
login_manager.login_message_category = "warning"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated

def staff_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_staff:
            abort(403)
        if current_user.status != "active":
            flash("Your account is pending admin approval.", "warning")
            return redirect(url_for("index"))
        return f(*args, **kwargs)
    return decorated

def trekker_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_trekker:
            abort(403)
        return f(*args, **kwargs)
    return decorated

def log_activity(type_, message, user=None):
    entry = ActivityLog(
        type=type_,
        message=message,
        user_id=user.id if user else None,
        user_name=user.name if user else None,
    )
    db.session.add(entry)
