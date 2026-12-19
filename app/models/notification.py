from sqlalchemy import Enum as SAEnum

from app import db
from app.expert_moderation.enums.enums import enum_values
from app.profiles.enums.notification_type_enum import NotificationType
from app.utils.time import utc_now


class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)

    to_user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    from_user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False, nullable=False, index=True)

    notification_type = db.Column(
        SAEnum(
            NotificationType, name="notification_type_enum", values_callable=enum_values
        ),
        nullable=False,
        default=NotificationType.IN_APP,
        index=True,
    )

    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    recipient = db.relationship(
        "User", foreign_keys=[to_user_id], backref="notifications"
    )
    sender = db.relationship("User", foreign_keys=[from_user_id])

    def to_dict(self) -> dict:
        n_type = (
            self.notification_type.value
            if hasattr(self.notification_type, "value")
            else self.notification_type
        )
        return {
            "id": self.id,
            "to_user_id": self.to_user_id,
            "from_user_id": self.from_user_id,
            "message": self.message,
            "is_read": self.is_read,
            "type": n_type,
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self) -> str:
        return f"<Notification id={self.id} to={self.to_user_id} read={self.is_read}>"
