from sqlalchemy import CheckConstraint
from app import db
from app.utils.time import utc_now
from sqlalchemy import Numeric
from app.models.enums import TransactionType, TransactionStatus, enum_values
from sqlalchemy import Enum as SAEnum


class ExpertRating(db.Model):
    __tablename__ = 'expert_ratings'

    id = db.Column(db.Integer, primary_key=True)

    client_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete="CASCADE"), nullable=False)
    expert_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete="CASCADE"), nullable=False, index=True)
    request_id = db.Column(db.Integer, db.ForeignKey('requests.id', ondelete="CASCADE"), nullable=False, unique=True)

    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=utc_now)

    __table_args__ = (
        CheckConstraint('rating >= 1 AND rating <= 5', name='check_rating_range'),
    )

    expert = db.relationship("User", foreign_keys=[expert_id], backref="ratings_received")
    client = db.relationship("User", foreign_keys=[client_id], backref="ratings_given")
    request = db.relationship("Request", backref=db.backref("rating", uselist=False))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "client_username": self.client.username,
            "rating": self.rating,
            "comment": self.comment,
            "created_at": self.created_at.isoformat()
        }




class Transaction(db.Model):
    __tablename__ = 'transactions'

    id = db.Column(db.Integer, primary_key=True)

    expert_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete="CASCADE"), nullable=False, index=True)
    request_id = db.Column(db.Integer, db.ForeignKey('requests.id', ondelete="SET NULL"), nullable=True)

    amount = db.Column(Numeric(10, 2), nullable=False)

    type = db.Column(
        SAEnum(TransactionType, name="transaction_type_enum", values_callable=enum_values),
        nullable=False, index=True
    )
    status = db.Column(
        SAEnum(TransactionStatus, name="transaction_status_enum", values_callable=enum_values),
        nullable=False, default=TransactionStatus.PENDING, index=True
    )

    created_at = db.Column(db.DateTime, default=utc_now)

    expert = db.relationship("User", backref="transactions")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "amount": float(self.amount),
            "type": self.type.value if hasattr(self.type, 'value') else self.type,
            "status": self.status.value if hasattr(self.status, 'value') else self.status,
            "request_id": self.request_id,
            "created_at": self.created_at.isoformat()
        }