from app import db
from datetime import datetime


class TelegramIntegration(db.Model):
    __tablename__ = "telegram_integrations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)

    chat_id = db.Column(db.String(50), nullable=True, unique=True)
    is_active = db.Column(db.Boolean, default=False)

    verification_code = db.Column(db.String(10), nullable=True)
    verification_expires_at = db.Column(db.DateTime, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    verified_at = db.Column(db.DateTime, nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    notifications_sent = db.Column(db.Integer, default=0)
    notifications_failed = db.Column(db.Integer, default=0)
    last_notification_at = db.Column(db.DateTime, nullable=True)

    user = db.relationship("User", backref="telegram_integration", uselist=False)

    def generate_verification_code(self):
        import random
        self.verification_code = str(random.randint(100000, 999999))
        from datetime import timedelta
        self.verification_expires_at = datetime.utcnow() + timedelta(minutes=10)
        db.session.commit()
        return self.verification_code

    def verify(self, code: str) -> bool:
        if not self.verification_code or not self.verification_expires_at:
            return False

        if datetime.utcnow() > self.verification_expires_at:
            return False

        if self.verification_code != code:
            return False

        self.is_active = True
        self.verified_at = datetime.utcnow()
        self.verification_code = None
        self.verification_expires_at = None
        db.session.commit()
        return True

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "is_active": self.is_active,
            "chat_id": self.chat_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "verified_at": self.verified_at.isoformat() if self.verified_at else None,
            "notifications_sent": self.notifications_sent,
            "notifications_failed": self.notifications_failed,
            "last_notification_at": self.last_notification_at.isoformat() if self.last_notification_at else None
        }

    def __repr__(self):
        return f"<TelegramIntegration user_id={self.user_id} active={self.is_active}>"