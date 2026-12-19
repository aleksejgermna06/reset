from __future__ import annotations

import logging
import uuid
from typing import Any, Dict, List, Optional

from injector import inject

from app.core.config import Config
from app.recommendations.ab_testing import ABTestService
from app.recommendations.algorithms.collaborative import CollaborativeFilteringRecommender
from app.recommendations.algorithms.content_based import ContentBasedRecommender
from app.recommendations.algorithms.contextual import ContextualChecklistRecommender
from app.recommendations.algorithms.expert_ranker import ExpertRecommender
from app.recommendations.algorithms.hybrid import HybridRecommender
from app.recommendations.enums import ABVariant, RecAlgorithm
from app.recommendations.feature_store.client import FeatureStoreClient
from app.recommendations.redis_cache import RecommendationRedisCache
from app.recommendations.repository import RecommendationRepository

logger = logging.getLogger(__name__)


class RecommendationService:
    _seeded = False

    @inject
    def __init__(self, repository: RecommendationRepository):
        self._repo = repository
        self._redis = RecommendationRedisCache()
        self._ab = ABTestService(self._redis)
        self._features = FeatureStoreClient(self._redis)
        self._cb = ContentBasedRecommender()
        self._cf = CollaborativeFilteringRecommender(self._redis)
        self._expert_ranker = ExpertRecommender()
        self._contextual = ContextualChecklistRecommender()
        self._hybrid = HybridRecommender()

    def get_hybrid_recommendations(
        self,
        user_id: Optional[int],
        request_id: Optional[int] = None,
        session_id: Optional[str] = None,
        limit: int = 8,
    ) -> Dict[str, Any]:
        if not Config.ENABLE_RECOMMENDATIONS:
            return self._empty_payload("disabled")

        if not RecommendationService._seeded:
            self._repo.seed_partner_plants_if_empty()
            self._repo.seed_checklists_if_empty()
            RecommendationService._seeded = True

        session_id = session_id or str(uuid.uuid4())
        variant = self._ab.assign_variant(user_id, session_id)
        weights = self._ab.blend_weights(variant)
        algorithm = self._ab.algorithm_label(variant)

        cache_key = f"rec:hybrid:{user_id}:{request_id}:{variant}:{limit}"
        cached = self._redis.get_json(cache_key)
        if cached:
            return cached

        context = {}
        if request_id:
            context = self._repo.get_request_context(request_id) or {}
            self._features.get_request_context_features(request_id)
        if user_id:
            self._features.get_user_features(user_id)

        plants_catalog = [p.to_dict() for p in self._repo.list_active_plants()]
        disease = context.get("disease_label", "")

        cb_plants = self._cb.recommend_plants(plants_catalog, context, limit=limit)
        cf_plants = []
        if user_id and variant in (ABVariant.CF.value, ABVariant.HYBRID.value):
            cf_plants = self._cf.user_based_plants(user_id, plants_catalog, limit=limit)

        if variant == ABVariant.CB.value:
            similar_plants = cb_plants
        elif variant == ABVariant.CF.value:
            similar_plants = cf_plants or cb_plants
        else:
            similar_plants = self._hybrid.merge_plants(cb_plants, cf_plants, weights, limit=limit)

        cb_treatments = self._repo.treatments_from_successful_cases(disease, limit=limit)
        item_treatments = []
        if variant in (ABVariant.CF.value, ABVariant.HYBRID.value):
            item_treatments = self._cf.item_based_treatments(disease, cb_treatments, limit=limit)

        if variant == ABVariant.CB.value:
            treatments = cb_treatments[:limit]
        elif variant == ABVariant.CF.value:
            treatments = item_treatments or cb_treatments[:limit]
        else:
            treatments = self._hybrid.merge_treatments(cb_treatments, item_treatments, weights, limit=limit)

        experts_raw = self._repo.get_experts_for_ranking()
        expert_ids = [e["id"] for e in experts_raw]
        expert_features = self._features.online_get_expert_features(expert_ids)
        experts = self._expert_ranker.rank(experts_raw, context, expert_features, limit=limit)

        checklists = [
            c.to_dict() for c in self._repo.list_checklists(disease)
        ]
        contextual_checklists = self._contextual.recommend(checklists, context, limit=3)

        payload = {
            "ab_variant": variant,
            "algorithm": algorithm,
            "session_id": session_id,
            "request_id": request_id,
            "similar_plants": similar_plants,
            "treatments": treatments,
            "experts": experts,
            "checklists": contextual_checklists,
            "context": {
                "species": context.get("species"),
                "disease_label": disease,
            },
        }

        self._redis.set_json(cache_key, payload)
        self._repo.log_impression(user_id, session_id, variant, request_id, {
            "counts": {
                "plants": len(similar_plants),
                "treatments": len(treatments),
                "experts": len(experts),
                "checklists": len(contextual_checklists),
            }
        })
        return payload

    def submit_feedback(
        self,
        user_id: Optional[int],
        session_id: Optional[str],
        item_type: str,
        item_id: str,
        feedback: int,
        request_id: Optional[int] = None,
        algorithm: Optional[str] = None,
        ab_variant: Optional[str] = None,
    ) -> dict:
        if feedback not in (1, -1):
            feedback = 1 if feedback > 0 else -1

        variant = ab_variant or self._ab.assign_variant(user_id, session_id)
        algo = algorithm or self._ab.algorithm_label(variant)

        row = self._repo.save_feedback(
            user_id=user_id,
            session_id=session_id,
            item_type=item_type,
            item_id=item_id,
            feedback=feedback,
            algorithm=algo,
            ab_variant=variant,
            request_id=request_id,
        )

        if request_id:
            self._redis.delete_pattern(f"rec:hybrid:{user_id}:{request_id}:*")

        return row.to_dict()

    def refresh_models(self) -> dict:
        from app.recommendations.training.als_trainer import train_als_and_store
        from app.recommendations.training.data_builder import sync_interactions_from_db

        sync_interactions_from_db()
        result = train_als_and_store(self._redis)

        feast_path = "data/user_plant_interactions.parquet"
        try:
            exported = self._features.materialize_interactions_parquet(feast_path)
            result["feast_export_rows"] = exported
        except Exception as exc:
            logger.warning("Feast export skipped: %s", exc)

        self._redis.delete_pattern("rec:hybrid:*")
        return result

    @staticmethod
    def _empty_payload(reason: str) -> dict:
        return {
            "ab_variant": ABVariant.HYBRID.value,
            "algorithm": RecAlgorithm.HYBRID.value,
            "similar_plants": [],
            "treatments": [],
            "experts": [],
            "checklists": [],
            "disabled_reason": reason,
        }
