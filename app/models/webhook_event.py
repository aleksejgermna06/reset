from app import db
from datetime import datetime, timedelta


class WebhookEvent(db.Model):
    """Очередь вебхуков с retry механизмом"""
    __tablename__ = "webhook_events"

    id = db.Column(db.Integer, primary_key=True)
    event_type = db.Column(db.String(100), nullable=False)
    payload = db.Column(db.JSON, nullable=False)
    url = db.Column(db.String(500), nullable=False)

    attempts = db.Column(db.Integer, default=0)
    max_attempts = db.Column(db.Integer, default=5)
    next_retry_at = db.Column(db.DateTime, nullable=True)
    last_error = db.Column(db.Text, nullable=True)

    status = db.Column(db.String(50), default='pending')  # pending, success, failed, dead
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)

    def calculate_next_retry(self):
        delays = [0, 60, 300, 900, 3600, 7200]
        delay = delays[min(self.attempts, len(delays) - 1)]

        import random
        jitter = random.uniform(0.8, 1.2)
        delay = delay * jitter

        self.next_retry_at = datetime.utcnow() + timedelta(seconds=delay)

    def to_dict(self):
        return {
            "id": self.id,
            "event_type": self.event_type,
            "payload": self.payload,
            "url": self.url,
            "attempts": self.attempts,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "next_retry_at": self.next_retry_at.isoformat() if self.next_retry_at else None
        }