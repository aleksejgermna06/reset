from app import db
from app.utils.time import utc_now
from sqlalchemy.dialects.postgresql import JSONB


class MlTrainingExample(db.Model):
    __tablename__ = "ml_training_examples"

    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey("requests.id", ondelete="CASCADE"), nullable=False, index=True)
    photo_id = db.Column(db.Integer, db.ForeignKey("request_photos.id", ondelete="CASCADE"), nullable=False, index=True)
    diagnosis_id = db.Column(db.Integer, db.ForeignKey("diagnoses.id", ondelete="CASCADE"), nullable=False, index=True)
    expert_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    image_url = db.Column(db.String(500), nullable=True)
    ai_predictions = db.Column(JSONB, nullable=False, default=list)
    ai_top_prediction = db.Column(db.String(255), nullable=True, index=True)
    expert_label = db.Column(db.String(255), nullable=False, index=True)
    was_corrected = db.Column(db.Boolean, nullable=False, default=False, index=True)

    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    trained_at = db.Column(db.DateTime, nullable=True, index=True)

    request = db.relationship("Request", backref=db.backref("ml_training_examples", lazy="dynamic"))
    photo = db.relationship("RequestPhoto", backref=db.backref("ml_training_examples", lazy="dynamic"))
    diagnosis = db.relationship("Diagnosis", backref=db.backref("ml_training_examples", lazy="dynamic"))
    expert = db.relationship("User", backref=db.backref("ml_training_examples", lazy="dynamic"))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "request_id": self.request_id,
            "photo_id": self.photo_id,
            "diagnosis_id": self.diagnosis_id,
            "expert_id": self.expert_id,
            "image_url": self.image_url,
            "ai_predictions": self.ai_predictions or [],
            "ai_top_prediction": self.ai_top_prediction,
            "expert_label": self.expert_label,
            "was_corrected": self.was_corrected,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "trained_at": self.trained_at.isoformat() if self.trained_at else None,
        }

