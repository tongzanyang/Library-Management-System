from datetime import datetime, timezone
import uuid
from app.extensions import db


class LoginHistory(db.Model):
    __tablename__ = "login_history"

    visit_id = db.Column(db.String(36), primary_key=True, unique=True)
    username = db.Column(db.String(50), nullable=False)
    ip_address = db.Column(db.String(45), nullable=False)
    user_type = db.Column(db.Integer, nullable=False)
    login_time = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    def __init__(self, **kwargs):
        if "visit_id" not in kwargs:
            kwargs["visit_id"] = str(uuid.uuid4())
        super(LoginHistory, self).__init__(**kwargs)

    def to_dict(self):
        return {
            "visit_id": self.visit_id,
            "username": self.username,
            "ip_address": self.ip_address,
            "user_type": self.user_type,
            "login_time": self.login_time.isoformat() if self.login_time else None,
        }

