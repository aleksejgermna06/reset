from sqlalchemy import Enum as SAEnum
from sqlalchemy import Numeric

from app import db
from app.expert.enums.transaction_enums import TransactionStatus, TransactionType
from app.expert_moderation.enums.enums import enum_values
from app.utils.time import utc_now


class Transaction(db.Model):
    __tablename__ = "transactions"

    id = db.Column(db.Integer, primary_key=True)

    expert_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    request_id = db.Column(
        db.Integer, db.ForeignKey("requests.id", ondelete="SET NULL"), nullable=True
    )

    amount = db.Column(Numeric(10, 2), nullable=False)

    type = db.Column(
        SAEnum(
            TransactionType, name="transaction_type_enum", values_callable=enum_values
        ),
        nullable=False,
        index=True,
    )
    status = db.Column(
        SAEnum(
            TransactionStatus,
            name="transaction_status_enum",
            values_callable=enum_values,
        ),
        nullable=False,
        default=TransactionStatus.PENDING,
        index=True,
    )

    created_at = db.Column(db.DateTime, default=utc_now)

    expert = db.relationship("User", backref="transactions")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "amount": float(self.amount),
            "type": self.type.value if hasattr(self.type, "value") else self.type,
            "status": self.status.value
            if hasattr(self.status, "value")
            else self.status,
            "request_id": self.request_id,
            "created_at": self.created_at.isoformat(),
        }
