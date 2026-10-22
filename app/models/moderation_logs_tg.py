from app import db
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSON


class ModerationLog(db.Model):
    """Лог модерации"""
    __tablename__ = 'moderation_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    chat_id = db.Column(db.String(100))
    message_text = db.Column(db.Text)
    rule_id = db.Column(db.Integer, db.ForeignKey('moderation_rules.id'))
    action_taken = db.Column(db.String(20))  # blocked, warned, deleted
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    moderator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    moderator_note = db.Column(db.String(500), nullable=True)

    user = db.relationship('User', foreign_keys=[user_id])
    rule = db.relationship('ModerationRule', foreign_keys=[rule_id])
    moderator = db.relationship('User', foreign_keys=[moderator_id])