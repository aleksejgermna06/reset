from sqlalchemy import CheckConstraint

from app import db
from app.utils.time import utc_now


class ExpertRating(db.Model):
    __tablename__ = "expert_ratings"

    id = db.Column(db.Integer, primary_key=True)

    client_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    expert_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    request_id = db.Column(
        db.Integer,
        db.ForeignKey("requests.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )

    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=utc_now)

    __table_args__ = (
        CheckConstraint("rating >= 1 AND rating <= 5", name="check_rating_range"),
    )

    expert = db.relationship(
        "User", foreign_keys=[expert_id], backref="ratings_received"
    )
    client = db.relationship("User", foreign_keys=[client_id], backref="ratings_given")
    request = db.relationship("Request", backref=db.backref("rating", uselist=False))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "client_username": self.client.username,
            "rating": self.rating,
            "comment": self.comment,
            "created_at": self.created_at.isoformat(),
        }
