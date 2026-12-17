from app import db
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSON


class ModerationRule(db.Model):
    """Правила модерации"""
    __tablename__ = 'moderation_rules'

    id = db.Column(db.Integer, primary_key=True)
    rule_type = db.Column(db.String(20), nullable=False)
    pattern = db.Column(db.String(500), nullable=False)
    action = db.Column(db.String(20), default='block')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))

    description = db.Column(db.String(200))
    severity = db.Column(db.Integer, default=1)

    def to_dict(self):
        return {
            'id': self.id,
            'rule_type': self.rule_type,
            'pattern': self.pattern,
            'action': self.action,
            'is_active': self.is_active,
            'description': self.description,
            'severity': self.severity
        }