from app import db
from datetime import datetime

class RateLimitLog(db.Model):
    """Лог лимитов запросов"""
    __tablename__ = "rate_limit_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    action = db.Column(db.String(100), nullable=False)  # payment, withdrawal
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    blocked = db.Column(db.Boolean, default=False)

    @classmethod
    def log_request(cls, user_id: int, action: str, blocked: bool = False):
        log = cls(user_id=user_id, action=action, blocked=blocked)
        db.session.add(log)
        db.session.commit()