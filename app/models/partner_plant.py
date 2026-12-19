from app import db
from app.utils.time import utc_now


class PartnerPlant(db.Model):
    """Партнёрский каталог растений для рекомендаций."""

    __tablename__ = "partner_plants"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(128), unique=True, nullable=False, index=True)
    display_name = db.Column(db.String(255), nullable=False)
    species = db.Column(db.String(128), nullable=False, index=True)
    disease_label = db.Column(db.String(255), nullable=True, index=True)
    ml_class_label = db.Column(db.String(255), nullable=True, index=True)
    care_profile = db.Column(db.JSON, nullable=False, default=dict)
    partner_name = db.Column(db.String(128), nullable=True)
    partner_url = db.Column(db.String(512), nullable=True)
    image_url = db.Column(db.String(512), nullable=True)
    description = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    popularity_score = db.Column(db.Float, default=0.0, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "slug": self.slug,
            "display_name": self.display_name,
            "species": self.species,
            "disease_label": self.disease_label,
            "ml_class_label": self.ml_class_label,
            "care_profile": self.care_profile or {},
            "partner_name": self.partner_name,
            "partner_url": self.partner_url,
            "image_url": self.image_url,
            "description": self.description,
            "popularity_score": self.popularity_score,
        }
