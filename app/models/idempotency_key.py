from app import db
from datetime import datetime, timedelta
import uuid


class IdempotencyKey(db.Model):
    """Идемпотентные ключи для защиты от дублей"""
    __tablename__ = "idempotency_keys"

    key = db.Column(db.String(255), primary_key=True)
    response = db.Column(db.JSON, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    expires_at = db.Column(db.DateTime, nullable=False, index=True)

    @classmethod
    def create(cls, key: str, response: dict, ttl_hours: int = 24):
        """Создать идемпотентный ключ"""
        idempotency = cls(
            key=key,
            response=response,
            expires_at=datetime.utcnow() + timedelta(hours=ttl_hours)
        )
        db.session.add(idempotency)
        db.session.commit()
        return idempotency

    @classmethod
    def get(cls, key: str):
        """Получить существующий ключ"""
        return cls.query.get(key)

    @classmethod
    def cleanup_expired(cls):
        """Очистка просроченных ключей (запускать по расписанию)"""
        deleted = cls.query.filter(cls.expires_at < datetime.utcnow()).delete()
        db.session.commit()
        return deleted