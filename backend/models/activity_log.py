from datetime import datetime
from db.database import db

class ActivityLog(db.Model):
    __tablename__ = "activity_log"
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(50), nullable=False)
    message = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer)
    user_name = db.Column(db.String(120))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
