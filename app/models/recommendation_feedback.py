from app import db
from app.utils.time import utc_now


class RecommendationFeedback(db.Model):
    __tablename__ = "recommendation_feedback"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    session_id = db.Column(db.String(64), nullable=True, index=True)
    item_type = db.Column(db.String(32), nullable=False, index=True)
    item_id = db.Column(db.String(128), nullable=False)
    feedback = db.Column(db.SmallInteger, nullable=False)
    algorithm = db.Column(db.String(32), nullable=False)
    ab_variant = db.Column(db.String(16), nullable=False, index=True)
    request_id = db.Column(db.Integer, nullable=True, index=True)
    context = db.Column(db.JSON, nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "item_type": self.item_type,
            "item_id": self.item_id,
            "feedback": self.feedback,
            "algorithm": self.algorithm,
            "ab_variant": self.ab_variant,
        }


class RecommendationImpression(db.Model):
    __tablename__ = "recommendation_impressions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=True, index=True)
    session_id = db.Column(db.String(64), nullable=True, index=True)
    ab_variant = db.Column(db.String(16), nullable=False, index=True)
    request_id = db.Column(db.Integer, nullable=True, index=True)
    payload = db.Column(db.JSON, nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
