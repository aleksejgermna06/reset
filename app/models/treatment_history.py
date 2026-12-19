from app import db
from app.utils.time import utc_now


class TreatmentHistory(db.Model):
    __tablename__ = "treatment_histories"

    id = db.Column(db.Integer, primary_key=True)

    diagnosis_id = db.Column(
        db.Integer,
        db.ForeignKey("diagnoses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    client_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    tracker_id = db.Column(
        db.Integer,
        db.ForeignKey("recovery_trackers.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    comment = db.Column(db.Text, nullable=False)
    update_plan = db.Column(db.Text, nullable=True)

    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    diagnosis = db.relationship(
        "Diagnosis", backref=db.backref("history", lazy="dynamic")
    )
    tracker = db.relationship("RecoveryTracker", backref="history_entries")
    client = db.relationship("User", backref="treatment_history_logs")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "diagnosis_id": self.diagnosis_id,
            "client_id": self.client_id,
            "tracker_id": self.tracker_id,
            "comment": self.comment,
            "update_plan": self.update_plan,
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self) -> str:
        return f"<TreatmentHistory id={self.id} diagnosis_id={self.diagnosis_id} created={self.created_at}>"
