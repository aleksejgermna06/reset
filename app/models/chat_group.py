# app/models/chat_group.py
from app import db
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSON


class ChatGroup(db.Model):
    """Модель для управления групповыми чатами"""
    __tablename__ = 'chat_groups'

    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.String(100), unique=True, nullable=False)  # Telegram group ID
    invite_link = db.Column(db.String(500), nullable=True)  # Ссылка-приглашение

    # Статусы: free, occupied, closed
    status = db.Column(db.String(20), default='free', nullable=False)

    # Связь с заявкой
    request_id = db.Column(db.Integer, db.ForeignKey('requests.id'), nullable=True)

    # Участники
    client_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    expert_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    # Дополнительные данные (переименовали с metadata)
    extra_data = db.Column(JSON, default={})

    # Временные метки
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    occupied_at = db.Column(db.DateTime, nullable=True)
    closed_at = db.Column(db.DateTime, nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Связи
    request = db.relationship('Request', backref='chat_group', foreign_keys=[request_id])
    client = db.relationship('User', foreign_keys=[client_id], backref='chat_groups_as_client')
    expert = db.relationship('User', foreign_keys=[expert_id], backref='chat_groups_as_expert')

    def to_dict(self):
        return {
            'id': self.id,
            'group_id': self.group_id,
            'invite_link': self.invite_link,
            'status': self.status,
            'request_id': self.request_id,
            'client_id': self.client_id,
            'expert_id': self.expert_id,
            'extra_data': self.extra_data,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'occupied_at': self.occupied_at.isoformat() if self.occupied_at else None,
            'closed_at': self.closed_at.isoformat() if self.closed_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f"<ChatGroup {self.group_id} ({self.status})>"