from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import JSONB

from app import db
from app.expert_moderation.enums.enums import enum_values
from app.requests.enums.statuses import PaymentStatus, RequestStatus
from app.utils.time import utc_now


class Request(db.Model):
    __tablename__ = "requests"

    id = db.Column(db.Integer, primary_key=True)

    client_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    status = db.Column(
        SAEnum(
            RequestStatus,
            name="request_status_enum",
            values_callable=enum_values,
        ),
        nullable=False,
        default=RequestStatus.NEW,
        index=True,
    )

    description = db.Column(db.Text, nullable=False)
    care_conditions = db.Column(JSONB, nullable=False, default=dict)

    payment_status = db.Column(
        SAEnum(
            PaymentStatus,
            name="payment_status_enum",
            values_callable=enum_values,
        ),
        nullable=False,
        default=PaymentStatus.UNPAID,
        index=True,
    )

    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

    photos = db.relationship(
        "RequestPhoto",
        back_populates="request",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    responses = db.relationship(
        "ExpertResponse", back_populates="request", cascade="all, delete-orphan"
    )
    client = db.relationship("User", back_populates="requests", lazy="selectin")

    def to_dict(self, include_photos: bool = False) -> dict:
        status = (
            self.status.value if isinstance(self.status, RequestStatus) else self.status
        )
        payment = (
            self.payment_status.value
            if isinstance(self.payment_status, PaymentStatus)
            else self.payment_status
        )
        data = {
            "id": self.id,
            "client_id": self.client_id,
            "status": status,
            "description": self.description,
            "care_conditions": self.care_conditions,
            "payment_status": payment,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

        if include_photos:
            data["photos"] = [p.to_dict() for p in self.photos]
        else:
            main_photo = next((p for p in self.photos if p.is_main), None)
            if main_photo:
                data["main_photo"] = main_photo.to_dict()
            else:
                data["main_photo"] = None

        return data

    def __repr__(self) -> str:
        return f"<DiagnosticRequest id={self.id} client_id={self.client_id}>"
