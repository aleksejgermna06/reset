from __future__ import annotations
import logging
import os
from typing import Any, Dict, List, Optional
from app.recommendations.redis_cache import RecommendationRedisCache

logger = logging.getLogger(__name__)

class FeatureStoreClient:
    def __init__(self, redis_cache: Optional[RecommendationRedisCache] = None):
        self._redis = redis_cache or RecommendationRedisCache()
        self._feast_store = None
        self._init_feast()

    def _init_feast(self) -> None:
        repo = os.getenv("FEAST_REPO_PATH", "feast_repo")
        if not os.path.isdir(repo):
            return
        try:
            from feast import FeatureStore

            self._feast_store = FeatureStore(repo_path=repo)
            logger.info("Feast feature store loaded from %s", repo)
        except Exception as exc:
            logger.info("Feast unavailable, using PG/Redis fallback: %s", exc)

    def get_user_features(self, user_id: int) -> Dict[str, Any]:
        cached = self._redis.get_json(f"fs:user:{user_id}")
        if cached:
            return cached

        from app.recommendations.repository import RecommendationRepository

        repo = RecommendationRepository()
        features = repo.build_user_feature_vector(user_id)
        self._redis.set_json(f"fs:user:{user_id}", features, ttl=1800)
        return features

    def get_request_context_features(self, request_id: int) -> Dict[str, Any]:
        cached = self._redis.get_json(f"fs:request:{request_id}")
        if cached:
            return cached

        from app.recommendations.repository import RecommendationRepository

        repo = RecommendationRepository()
        features = repo.build_request_context_features(request_id)
        self._redis.set_json(f"fs:request:{request_id}", features, ttl=900)
        return features


    def online_get_expert_features(self, expert_ids: List[int]) -> Dict[int, Dict[str, Any]]:
        if self._feast_store:
            try:
                rows = self._feast_store.get_online_features(
                    features=[
                        "expert_disease_features:avg_rating",
                        "expert_disease_features:completed_cases",
                        "expert_disease_features:top_disease",
                    ],
                    entity_rows=[{"expert_id": eid} for eid in expert_ids],
                ).to_dict()
                result = {}
                for i, eid in enumerate(expert_ids):
                    result[eid] = {
                        "avg_rating": rows.get("avg_rating", [0])[i],
                        "completed_cases": rows.get("completed_cases", [0])[i],
                        "top_disease": rows.get("top_disease", [""])[i],
                    }
                return result
            except Exception as exc:
                logger.debug("Feast online features failed: %s", exc)

        from app.recommendations.repository import RecommendationRepository

        repo = RecommendationRepository()
        return {eid: repo.build_expert_feature_vector(eid) for eid in expert_ids}

    def materialize_interactions_parquet(self, path: str) -> int:
        from app.recommendations.training.data_builder import export_interactions_parquet

        return export_interactions_parquet(path)
