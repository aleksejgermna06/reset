from app import db
from app.utils.time import utc_now


class Diagnosis(db.Model):
    __tablename__ = "diagnoses"

    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(
        db.Integer,
        db.ForeignKey("requests.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    expert_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    qr_token = db.Column(db.String(64), unique=True, nullable=True)
    plant_name = db.Column(db.String(200), nullable=True)

    diagnosis_text = db.Column(db.Text, nullable=False)
    treatment_text = db.Column(db.Text)
    treatment_plan = db.Column(db.Text)
    prevention = db.Column(db.Text)
    recommendation = db.Column(db.Text)

    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=utc_now, onupdate=utc_now, nullable=False
    )

    request = db.relationship("Request", backref=db.backref("diagnosis", uselist=False))
    expert = db.relationship("User", backref="expert_diagnoses")
    tracker = db.relationship(
        "RecoveryTracker",
        back_populates="diagnosis",
        uselist=False,
        cascade="all, delete-orphan",
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "request_id": self.request_id,
            "expert_id": self.expert_id,
            "diagnosis_text": self.diagnosis_text,
            "treatment_text": self.treatment_text,
            "treatment_plan": self.treatment_plan,
            "prevention": self.prevention,
            "recommendation": self.recommendation,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    def __repr__(self) -> str:
        return f"<Diagnosis id={self.id} request_id={self.request_id}>"
