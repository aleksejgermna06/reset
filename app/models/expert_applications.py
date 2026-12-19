from sqlalchemy import Enum as SAEnum
from sqlalchemy import Numeric

from app import db
from app.expert_moderation.enums.enums import ResponseStatus, enum_values
from app.utils.time import utc_now


class ExpertApplication(db.Model):
    __tablename__ = "expert_applications"

    id = db.Column(db.Integer, primary_key=True)
    expert_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    admin_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    status = db.Column(
        SAEnum(
            ResponseStatus, name="response_status_enum", values_callable=enum_values
        ),
        nullable=False,
        default=ResponseStatus.PENDING,
    )
    note = db.Column(db.Text, nullable=True)
    rejection_comment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now)

    expert = db.relationship("User", foreign_keys=[expert_id], backref="applications")
    admin = db.relationship("User", foreign_keys=[admin_id])
