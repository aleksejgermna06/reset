from sqlalchemy import Enum as SAEnum
from sqlalchemy import Numeric

from app import db
from app.expert_moderation.enums.enums import ResponseStatus, enum_values
from app.utils.time import utc_now


class ExpertResponse(db.Model):
    __tablename__ = "expert_responses"

    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(
        db.Integer, db.ForeignKey("requests.id", ondelete="CASCADE"), nullable=False
    )
    expert_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    cover_letter = db.Column(db.Text, nullable=False)
    price = db.Column(Numeric(10, 2), nullable=False)
    status = db.Column(
        SAEnum(
            ResponseStatus, name="response_status_enum", values_callable=enum_values
        ),
        nullable=False,
        default=ResponseStatus.PENDING,
    )
    created_at = db.Column(db.DateTime, default=utc_now)

    request = db.relationship("Request", back_populates="responses")
    expert = db.relationship("User", backref="sent_responses")

    @property
    def expert_name(self) -> str | None:
        if not self.expert:
            return None
        if self.expert.full_name:
            return self.expert.full_name
        return self.expert.username

    @property
    def status_value(self) -> str:
        return self.status.value if hasattr(self.status, "value") else str(self.status)
