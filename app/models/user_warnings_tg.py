from app import db
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSON


class UserWarning(db.Model):
    """Предупреждения пользователям"""
    __tablename__ = 'user_warnings'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    reason = db.Column(db.String(500))
    moderator_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=True)  # Если временное
    is_active = db.Column(db.Boolean, default=True)

    user = db.relationship('User', foreign_keys=[user_id])
    moderator = db.relationship('User', foreign_keys=[moderator_id])