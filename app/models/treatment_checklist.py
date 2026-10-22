from app import db
from app.utils.time import utc_now


class TreatmentChecklist(db.Model):
    __tablename__ = "treatment_checklists"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    disease_label = db.Column(db.String(255), nullable=False, index=True)
    species = db.Column(db.String(128), nullable=True, index=True)
    steps = db.Column(db.JSON, nullable=False, default=list)
    context_tags = db.Column(db.JSON, nullable=False, default=list)
    success_rate = db.Column(db.Float, default=0.5, nullable=False)
    source_cases = db.Column(db.Integer, default=0, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "disease_label": self.disease_label,
            "species": self.species,
            "steps": self.steps or [],
            "context_tags": self.context_tags or [],
            "success_rate": self.success_rate,
            "source_cases": self.source_cases,
        }
