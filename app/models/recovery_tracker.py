from datetime import timedelta
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import JSONB
from app import db
from app.expert_moderation.enums.enums import enum_values
from app.profiles.enums.tracker_status_enum import TrackerStatus
from app.utils.time import utc_now


def get_default_scheduled_date():
    return utc_now() + timedelta(days=14)


class RecoveryTracker(db.Model):
    __tablename__ = 'recovery_trackers'

    id = db.Column(db.Integer, primary_key=True)

    diagnosis_id = db.Column(
        db.Integer,
        db.ForeignKey('diagnoses.id', ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True
    )
    client_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id', ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    scheduled_date = db.Column(
        db.DateTime,
        default=get_default_scheduled_date,
        nullable=False
    )

    status = db.Column(
        SAEnum(TrackerStatus, name="tracker_status_enum", values_callable=enum_values),
        nullable=False,
        default=TrackerStatus.PENDING,
        index=True
    )

    follow_up_photos = db.Column(JSONB, nullable=False, default=list)

    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=utc_now,
        onupdate=utc_now,
        nullable=False
    )



    diagnosis = db.relationship("Diagnosis", back_populates="tracker")
    client = db.relationship("User", backref="trackers")

    def to_dict(self) -> dict:
        status_val = self.status.value if isinstance(self.status, TrackerStatus) else self.status
        return {
            "id": self.id,
            "diagnosis_id": self.diagnosis_id,
            "client_id": self.client_id,
            "scheduled_date": self.scheduled_date.isoformat(),
            "status": status_val,
            "follow_up_photos": self.follow_up_photos,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    def __repr__(self) -> str:
        return f"<RecoveryTracker id={self.id} diagnosis_id={self.diagnosis_id} status={self.status}>"