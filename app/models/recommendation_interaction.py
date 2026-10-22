from app import db
from app.utils.time import utc_now


class RecommendationInteraction(db.Model):

    __tablename__ = "recommendation_interactions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False, index=True)
    item_id = db.Column(db.String(128), nullable=False, index=True)
    item_type = db.Column(db.String(32), nullable=False, index=True)
    weight = db.Column(db.Float, nullable=False, default=1.0)
    event_time = db.Column(db.DateTime, default=utc_now, nullable=False, index=True)
    request_id = db.Column(db.Integer, nullable=True)
    meta = db.Column(db.JSON, nullable=True)
