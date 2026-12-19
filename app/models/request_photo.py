from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import JSONB

from app import db
from app.expert_moderation.enums.enums import enum_values
from app.uploads.enums.photo_ml_status_enum import PhotoMlStatus
from app.utils.time import utc_now


class RequestPhoto(db.Model):
    __tablename__ = "request_photos"

    id = db.Column(db.Integer, primary_key=True)
    diagnostic_request_id = db.Column(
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
        SAEnum(
            PhotoMlStatus,
            name="request_photo_ml_status_enum",
            values_callable=enum_values,
        ),
        nullable=False,
        default=PhotoMlStatus.PENDING,
        index=True,
    )
    primary_diseases = db.Column(JSONB, nullable=True)
    analysis_report = db.Column(db.Text, nullable=True)

    request = db.relationship("Request", back_populates="photos")

    @property
    def url(self) -> str:
        return self.s3_url

    def to_dict(self) -> dict:
        ml = (
            self.ml_status.value
            if isinstance(self.ml_status, PhotoMlStatus)
            else self.ml_status
        )
        return {
            "id": self.id,
            "request_id": self.diagnostic_request_id,
            "s3_url": self.s3_url,
            "thumbnail_url": self.thumbnail_url,
            "is_main": self.is_main,
            "uploaded_at": self.uploaded_at.isoformat(),
            "ml_status": ml,
            "primary_diseases": self.primary_diseases,
            "analysis_report": self.analysis_report,
        }

    def __repr__(self) -> str:
        return f"<RequestPhoto id={self.id} request_id={self.diagnostic_request_id} main={self.is_main}>"
