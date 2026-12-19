from app import db
from datetime import datetime
from sqlalchemy import Index
from app.chats.enums import RoomStatus


class ChatRoom(db.Model):
    __tablename__ = 'chat_rooms'

    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey('requests.id'), nullable=False, unique=True)
    client_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    expert_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    status = db.Column(db.String(20), default=RoomStatus.ACTIVE.value)

    last_message = db.Column(db.String(200), nullable=True)
    last_message_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_message_sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    client_unread = db.Column(db.Integer, default=0)
    expert_unread = db.Column(db.Integer, default=0)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        Index('idx_chat_rooms_request', 'request_id'),
        Index('idx_chat_rooms_client', 'client_id'),
        Index('idx_chat_rooms_expert', 'expert_id'),
        Index('idx_chat_rooms_updated', 'updated_at'),
        Index('idx_chat_rooms_status', 'status'),
    )

    def to_dict(self, current_user_id: int = None) -> dict:
        result = {
            'id': self.id,
            'request_id': self.request_id,
            'client_id': self.client_id,
            'expert_id': self.expert_id,
            'status': self.status,
            'last_message': self.last_message,
            'last_message_at': self.last_message_at.isoformat() if self.last_message_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

        if current_user_id:
            result['unread'] = self.client_unread if current_user_id == self.client_id else self.expert_unread

        return result