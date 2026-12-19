from __future__ import annotations

import logging
from collections import defaultdict
from typing import Dict, List, Tuple

from app import db
from app.models.diagnosis import Diagnosis
from app.models.partner_plant import PartnerPlant
from app.models.recommendation_interaction import RecommendationInteraction
from app.models.request import Request
from app.models.request_photo import RequestPhoto
from app.models.recovery_tracker import RecoveryTracker
from app.models.expert_rating import ExpertRating
from app.profiles.enums.tracker_status_enum import TrackerStatus
from app.recommendations.enums import RecItemType

logger = logging.getLogger(__name__)


def _parse_ml_label(label: str) -> Tuple[str, str]:
    if not label:
        return "unknown", ""
    parts = label.strip().split(" ", 1)
    if len(parts) == 1:
        return parts[0].lower(), ""
    return parts[0].lower(), parts[1]


def sync_interactions_from_db() -> int:
    """Синхронизировать interaction log из заявок/диагнозов."""
    from app.utils.time import utc_now

    existing = RecommendationInteraction.query.count()
    if existing > 100:
        return existing

    count = 0
    requests = Request.query.limit(5000).all()
    for req in requests:
        photos = RequestPhoto.query.filter_by(diagnostic_request_id=req.id).all()
        for photo in photos:
            diseases = photo.primary_diseases or []
            if isinstance(diseases, list):
                for entry in diseases[:2]:
                    label = entry.get("disease") if isinstance(entry, dict) else str(entry)
                    species, disease = _parse_ml_label(label)
                    plant = PartnerPlant.query.filter(
                        PartnerPlant.ml_class_label.ilike(f"%{label}%")
                    ).first()
                    if plant:
                        db.session.add(RecommendationInteraction(
                            user_id=req.client_id,
                            item_id=str(plant.id),
                            item_type=RecItemType.PLANT.value,
                            weight=float(entry.get("confidence", 0.7)) if isinstance(entry, dict) else 0.7,
                            request_id=req.id,
                            meta={"species": species, "disease": disease},
                        ))
                        count += 1

        diagnosis = Diagnosis.query.filter_by(request_id=req.id).first()
        if diagnosis:
            tracker = RecoveryTracker.query.filter_by(diagnosis_id=diagnosis.id).first()
            weight = 1.0
            if tracker and tracker.status == TrackerStatus.COMPLETED:
                weight = 2.0
            rating = ExpertRating.query.filter_by(request_id=req.id).first()
            if rating:
                weight += rating.rating / 5.0

            species, disease = _parse_ml_label(diagnosis.plant_name or diagnosis.diagnosis_text or "")
            db.session.add(RecommendationInteraction(
                user_id=req.client_id,
                item_id=f"treatment:{diagnosis.id}",
                item_type=RecItemType.TREATMENT.value,
                weight=weight,
                request_id=req.id,
                meta={"disease": disease, "species": species},
            ))
            count += 1

    db.session.commit()
    return count


def build_als_matrices() -> Tuple[dict, dict, dict]:
    """
    Returns:
        user_to_idx, item_to_idx, confidence_matrix as {(u,i): w}
    """
    sync_interactions_from_db()
    interactions = RecommendationInteraction.query.filter_by(
        item_type=RecItemType.PLANT.value
    ).all()

    user_ids = sorted({i.user_id for i in interactions})
    item_ids = sorted({i.item_id for i in interactions})
    user_to_idx = {uid: idx for idx, uid in enumerate(user_ids)}
    item_to_idx = {iid: idx for idx, iid in enumerate(item_ids)}

    matrix = {}
    for inter in interactions:
        u = user_to_idx.get(inter.user_id)
        it = item_to_idx.get(inter.item_id)
        if u is None or it is None:
            continue
        matrix[(u, it)] = matrix.get((u, it), 0.0) + inter.weight

    return user_to_idx, item_to_idx, matrix


def build_item_cf_disease_matrix() -> Tuple[dict, dict]:
    """Item-item matrix keys by disease label from successful cases."""
    interactions = RecommendationInteraction.query.filter_by(
        item_type=RecItemType.TREATMENT.value
    ).all()
    disease_users: Dict[str, set] = defaultdict(set)
    for inter in interactions:
        disease = (inter.meta or {}).get("disease", "unknown")
        disease_users[disease].add(inter.user_id)

    disease_ids = sorted(disease_users.keys())
    d_to_idx = {d: i for i, d in enumerate(disease_ids)}
    matrix = {}
    for d1 in disease_ids:
        for d2 in disease_ids:
            overlap = len(disease_users[d1] & disease_users[d2])
            if overlap:
                matrix[(d_to_idx[d1], d_to_idx[d2])] = float(overlap)
    return d_to_idx, matrix


def export_interactions_parquet(path: str) -> int:
    import os
    import pandas as pd

    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    rows = []
    for inter in RecommendationInteraction.query.all():
        rows.append({
            "user_id": inter.user_id,
            "plant_id": inter.item_id,
            "interaction_weight": inter.weight,
            "species": (inter.meta or {}).get("species", ""),
            "disease_label": (inter.meta or {}).get("disease", ""),
            "event_timestamp": inter.event_time,
        })
    if not rows:
        return 0
    pd.DataFrame(rows).to_parquet(path, index=False)
    return len(rows)
