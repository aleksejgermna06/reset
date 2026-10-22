from app.run import db
from datetime import datetime
from sqlalchemy import Index, Text
from sqlalchemy.dialects.postgresql import JSONB

class Message(db.Model):
    __tablename__ = 'messages'

    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('chat_rooms.id'), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    message_type = db.Column(db.String(20), default='text')
    content = db.Column(Text, nullable=False)
    meta_data = db.Column(db.JSON, default={})

    reactions = db.Column(JSONB, default={})

    is_read = db.Column(db.Boolean, default=False)
    is_deleted = db.Column(db.Boolean, default=False)
    is_edited = db.Column(db.Boolean, default=False)

    read_at = db.Column(db.DateTime, nullable=True)
    edited_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    __table_args__ = (
        Index('idx_messages_room', 'room_id'),
        Index('idx_messages_room_created', 'room_id', 'created_at'),
        Index('idx_messages_sender', 'sender_id'),
        Index('idx_messages_created', 'created_at'),
    )

    def to_dict(self, include_meta: bool = False) -> dict:
        result = {
            'id': self.id,
            'room_id': self.room_id,
            'sender_id': self.sender_id,
            'message_type': self.message_type,
            'content': self.content if not self.is_deleted else None,
            'is_read': self.is_read,
            'is_edited': self.is_edited,
            'is_deleted': self.is_deleted,
            'reactions': self.reactions or {},
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
        if include_meta and self.meta_data:
            result['meta_data'] = self.meta_data

        return result