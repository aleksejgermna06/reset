from app import db
from app.utils.time import utc_now
from sqlalchemy.dialects.postgresql import JSONB


class DiagnosticRequest(db.Model):
    __tablename__ = "requests"

    id = db.Column(db.Integer, primary_key=True)

    client_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    status = db.Column(
        db.Enum(
            "new",
            "proposals_received",
            "expert_selected",
            "in_progress",
            "diagnosed",
            "closed",
            "follow_up_needed",
            name="request_status_enum",
        ),
        nullable=False,
        default="new",
        index=True,
    )

    description = db.Column(db.Text, nullable=False)
    care_conditions = db.Column(JSONB, nullable=False, default=dict)

    payment_status = db.Column(
        db.Enum(
            "paid",
            "unpaid",
            "refunded",
            name="payment_status_enum",
        ),
        nullable=False,
        default="unpaid",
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

    def to_dict(self, include_photos: bool = False) -> dict:
        data = {
            "id": self.id,
            "client_id": self.client_id,
            "status": self.status,
            "description": self.description,
            "care_conditions": self.care_conditions,
            "payment_status": self.payment_status,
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


class RequestPhoto(db.Model):
    __tablename__ = "request_photos"

    id = db.Column(db.Integer, primary_key=True)

    request_id = db.Column(
        db.Integer,
        db.ForeignKey("requests.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    s3_url = db.Column(db.String(500), nullable=False, index=True)
    thumbnail_url = db.Column(db.String(500), nullable=True)

    is_main = db.Column(db.Boolean, nullable=False, default=False, index=True)
    uploaded_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    ml_status = db.Column(
        db.Enum(
            "pending",
            "processing",
            "done",
            "failed",
            name="request_photo_ml_status_enum",
        ),
        nullable=False,
        default="pending",
        index=True,
    )
    primary_diseases = db.Column(JSONB, nullable=True)
    analysis_report = db.Column(db.Text, nullable=True)

    request = db.relationship("DiagnosticRequest", back_populates="photos")


    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "request_id": self.request_id,
            "s3_url": self.s3_url,
            "thumbnail_url": self.thumbnail_url,
            "is_main": self.is_main,
            "uploaded_at": self.uploaded_at.isoformat(),
            "ml_status": self.ml_status,
            "primary_diseases": self.primary_diseases,
            "analysis_report": self.analysis_report,
        }

    def __repr__(self) -> str:
        return f"<RequestPhoto id={self.id} request_id={self.request_id} main={self.is_main}>"
