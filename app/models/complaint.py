from app import db
from datetime import datetime
from sqlalchemy import Enum as SAEnum
from app.expert_moderation.enums.enums import enum_values


class ComplaintStatus:
    PENDING = 'pending'
    IN_PROGRESS = 'in_progress'
    RESOLVED = 'resolved'
    REJECTED = 'rejected'


class Complaint(db.Model):
    __tablename__ = "complaints"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    complaint_type = db.Column(db.String(50), nullable=False)
    target_id = db.Column(db.Integer, nullable=True)

    text = db.Column(db.Text, nullable=True)
    voice_note_url = db.Column(db.String(500), nullable=True)
    voice_note_duration = db.Column(db.Integer, nullable=True)
    transcription = db.Column(db.Text, nullable=True)

    status = db.Column(db.String(50), default=ComplaintStatus.PENDING, index=True)

    admin_response = db.Column(db.Text, nullable=True)
    resolved_at = db.Column(db.DateTime, nullable=True)
    resolved_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = db.relationship("User", foreign_keys=[user_id], backref="complaints")
    admin = db.relationship("User", foreign_keys=[resolved_by], backref="resolved_complaints")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "user_name": self.user.username if self.user else None,
            "complaint_type": self.complaint_type,
            "target_id": self.target_id,
            "text": self.text,
            "transcription": self.transcription,
            "voice_note_url": self.voice_note_url,
            "voice_note_duration": self.voice_note_duration,
            "status": self.status,
            "admin_response": self.admin_response,
            "created_at": self.created_at.isoformat(),
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None
        }

    def __repr__(self):
        return f"<Complaint {self.id} by {self.user_id}>"