from __future__ import annotations

from collections import Counter
from decimal import Decimal
from typing import Any, Dict, List, Optional

from sqlalchemy import func

from app import db
from app.models.diagnosis import Diagnosis
from app.models.directory_diseases import DirectoryDisease
from app.models.expert_rating import ExpertRating
from app.models.expert_response import ExpertResponse
from app.models.partner_plant import PartnerPlant
from app.models.recommendation_feedback import RecommendationFeedback, RecommendationImpression
from app.models.request import Request
from app.models.request_photo import RequestPhoto
from app.models.recovery_tracker import RecoveryTracker
from app.models.treatment_checklist import TreatmentChecklist
from app.models.user import User
from app.profiles.enums.tracker_status_enum import TrackerStatus
from app.recommendations.training.data_builder import _parse_ml_label
from app.recommendations.plant_names import localized_name, image_for


class RecommendationRepository:

    def list_active_plants(self) -> List[PartnerPlant]:
        return PartnerPlant.query.filter_by(is_active=True).order_by(
            PartnerPlant.popularity_score.desc()
        ).all()

    def list_checklists(self, disease: Optional[str] = None) -> List[TreatmentChecklist]:
        q = TreatmentChecklist.query.filter_by(is_active=True)
        if disease:
            q = q.filter(TreatmentChecklist.disease_label.ilike(f"%{disease}%"))
        return q.order_by(TreatmentChecklist.success_rate.desc()).limit(50).all()

    def get_request_context(self, request_id: int) -> Optional[Dict[str, Any]]:
        req = Request.query.get(request_id)
        if not req:
            return None

        photos = RequestPhoto.query.filter_by(diagnostic_request_id=request_id).all()
        ml_labels = []
        max_conf = 0.0
        for p in photos:
            for entry in (p.primary_diseases or [])[:2]:
                if isinstance(entry, dict):
                    ml_labels.append(entry.get("disease", ""))
                    max_conf = max(max_conf, float(entry.get("confidence", 0)))
                else:
                    ml_labels.append(str(entry))

        top_label = ml_labels[0] if ml_labels else ""
        species, disease = _parse_ml_label(top_label)
        diagnosis = Diagnosis.query.filter_by(request_id=request_id).first()

        return {
            "request_id": request_id,
            "client_id": req.client_id,
            "species": species,
            "disease_label": disease or (diagnosis.diagnosis_text[:80] if diagnosis else ""),
            "ml_labels": ml_labels,
            "ml_confidence": max_conf,
            "care_conditions": req.care_conditions or {},
            "description": req.description,
        }

    def build_user_feature_vector(self, user_id: int) -> Dict[str, Any]:
        from app.models.recommendation_interaction import RecommendationInteraction

        interactions = RecommendationInteraction.query.filter_by(user_id=user_id).limit(200).all()
        species_counter: Counter = Counter()
        disease_counter: Counter = Counter()
        for inter in interactions:
            meta = inter.meta or {}
            if meta.get("species"):
                species_counter[meta["species"]] += 1
            if meta.get("disease"):
                disease_counter[meta["disease"]] += 1

        return {
            "user_id": user_id,
            "top_species": species_counter.most_common(3),
            "top_diseases": disease_counter.most_common(3),
            "interaction_count": len(interactions),
        }

    def build_request_context_features(self, request_id: int) -> Dict[str, Any]:
        ctx = self.get_request_context(request_id) or {}
        return ctx

    def build_expert_feature_vector(self, expert_id: int) -> Dict[str, Any]:
        avg_rating = db.session.query(func.avg(ExpertRating.rating)).filter(
            ExpertRating.expert_id == expert_id
        ).scalar() or 0

        completed = RecoveryTracker.query.join(Diagnosis).filter(
            Diagnosis.expert_id == expert_id,
            RecoveryTracker.status == TrackerStatus.COMPLETED,
        ).count()

        diagnoses = Diagnosis.query.filter_by(expert_id=expert_id).limit(100).all()
        diseases = [d.diagnosis_text[:40] for d in diagnoses if d.diagnosis_text]
        top_disease = diseases[0] if diseases else ""

        total = len(diagnoses) or 1
        return {
            "avg_rating": float(avg_rating) if not isinstance(avg_rating, Decimal) else float(avg_rating),
            "completed_cases": completed,
            "top_disease": top_disease,
            "success_rate": completed / total,
        }

    def treatments_from_successful_cases(self, disease_label: str, limit: int = 20) -> List[dict]:
        q = (
            db.session.query(Diagnosis, RecoveryTracker, ExpertRating)
            .join(RecoveryTracker, RecoveryTracker.diagnosis_id == Diagnosis.id)
            .outerjoin(ExpertRating, ExpertRating.request_id == Diagnosis.request_id)
            .filter(RecoveryTracker.status == TrackerStatus.COMPLETED)
        )
        if disease_label:
            q = q.filter(Diagnosis.diagnosis_text.ilike(f"%{disease_label}%"))

        results = []
        for diag, tracker, rating in q.limit(limit).all():
            success = 0.8
            if rating:
                success = min(1.0, rating.rating / 5.0 + 0.2)
            results.append({
                "id": diag.id,
                "disease_label": diag.diagnosis_text[:120],
                "treatment_plan": diag.treatment_plan,
                "prevention": diag.prevention,
                "success_rate": success,
                "expert_id": diag.expert_id,
            })
        return results

    def save_feedback(
        self,
        user_id: Optional[int],
        session_id: Optional[str],
        item_type: str,
        item_id: str,
        feedback: int,
        algorithm: str,
        ab_variant: str,
        request_id: Optional[int] = None,
        context: Optional[dict] = None,
    ) -> RecommendationFeedback:
        row = RecommendationFeedback(
            user_id=user_id,
            session_id=session_id,
            item_type=item_type,
            item_id=str(item_id),
            feedback=feedback,
            algorithm=algorithm,
            ab_variant=ab_variant,
            request_id=request_id,
            context=context,
        )
        db.session.add(row)
        db.session.commit()
        return row

    def log_impression(
        self,
        user_id: Optional[int],
        session_id: Optional[str],
        ab_variant: str,
        request_id: Optional[int],
        payload: dict,
    ) -> None:
        db.session.add(RecommendationImpression(
            user_id=user_id,
            session_id=session_id,
            ab_variant=ab_variant,
            request_id=request_id,
            payload=payload,
        ))
        db.session.commit()

    def get_experts_for_ranking(self) -> List[dict]:
        from app.expert.service import ExpertService
        from app.auth.user_repository import UserRepository
        from app.requests.repository import RequestRepository

        service = ExpertService(UserRepository(), RequestRepository())
        return service.get_all_experts()

    def seed_partner_plants_if_empty(self) -> int:
        if PartnerPlant.query.count() > 0:
            self._refresh_partner_plant_presentation()
            return 0

        import os
        import re

        root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        path = os.path.join(root, "app", "ml", "class_names.txt")

        labels = []
        try:
            with open(path, encoding="utf-8") as f:
                labels = [ln.strip() for ln in f if ln.strip()]
        except OSError:
            labels = ["Tomato Early Blight", "Rose healthy"]

        created = 0
        for label in labels:
            species, disease = _parse_ml_label(label)
            slug = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
            plant = PartnerPlant(
                slug=slug,
                display_name=localized_name(label),
                species=species.title(),
                disease_label=disease,
                ml_class_label=label,
                care_profile={"light": "bright_indirect", "watering": "moderate"},
                partner_name="GreenPartner",
                partner_url=f"/plant-shop?plant={slug}",
                image_url=image_for(label),
                description=f"Партнёрское растение: {localized_name(label)}",
                popularity_score=0.5,
            )
            db.session.add(plant)
            created += 1

        db.session.commit()
        return created

    def _refresh_partner_plant_presentation(self) -> None:
        changed = False
        for plant in PartnerPlant.query.filter(PartnerPlant.ml_class_label.isnot(None)).all():
            name = localized_name(plant.ml_class_label)
            image = image_for(plant.ml_class_label)
            if plant.display_name != name or plant.image_url != image:
                plant.display_name = name
                plant.image_url = image
                plant.description = f"Партнёрское растение: {name}"
                changed = True
        if changed:
            db.session.commit()

    def seed_checklists_if_empty(self) -> int:
        if TreatmentChecklist.query.count() > 0:
            return 0

        diseases = DirectoryDisease.query.limit(20).all()
        if not diseases:
            diseases_data = [
                ("Мучнистая роса", "tomato", ["fungicide", "ventilation"]),
                ("Корневая гниль", "general", ["drainage", "reduce_watering"]),
            ]
            created = 0
            for title, species, tags in diseases_data:
                db.session.add(TreatmentChecklist(
                    title=f"Чек-лист: {title}",
                    disease_label=title,
                    species=species,
                    steps=[
                        {"order": 1, "text": "Изолировать растение"},
                        {"order": 2, "text": "Удалить поражённые листья"},
                        {"order": 3, "text": "Обработать по инструкции"},
                        {"order": 4, "text": "Контроль через 7 дней"},
                    ],
                    context_tags=tags,
                    success_rate=0.75,
                    source_cases=12,
                ))
                created += 1
            db.session.commit()
            return created

        created = 0
        for d in diseases:
            db.session.add(TreatmentChecklist(
                title=f"Лечение: {d.name}",
                disease_label=d.name,
                species="general",
                steps=[
                    {"order": 1, "text": "Диагностика подтверждена"},
                    {"order": 2, "text": d.treatment_general[:200] if d.treatment_general else "Следовать плану эксперта"},
                ],
                context_tags=["general"],
                success_rate=0.7,
                source_cases=5,
            ))
            created += 1
        db.session.commit()
        return created
