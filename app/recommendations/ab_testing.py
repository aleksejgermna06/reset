import hashlib
import logging
import random
from typing import Dict, Tuple

from app.recommendations.enums import ABVariant, RecAlgorithm
from app.recommendations.redis_cache import RecommendationRedisCache

logger = logging.getLogger(__name__)

VARIANT_WEIGHTS: Dict[str, Dict[str, float]] = {
    ABVariant.CB.value: {"cb": 1.0, "user_cf": 0.0, "item_cf": 0.0},
    ABVariant.CF.value: {"cb": 0.0, "user_cf": 0.55, "item_cf": 0.45},
    ABVariant.HYBRID.value: {"cb": 0.35, "user_cf": 0.35, "item_cf": 0.30},
}

EXPERIMENT_SPLIT = {
    ABVariant.CB.value: 0.34,
    ABVariant.CF.value: 0.33,
    ABVariant.HYBRID.value: 0.33,
}


class ABTestService:
    def __init__(self, redis_cache: RecommendationRedisCache):
        self._redis = redis_cache

    def assign_variant(self, user_id: int | None, session_id: str | None) -> str:
        key = f"ab:{user_id or session_id or 'anon'}"
        cached = self._redis.get_json(key)
        if cached and cached.get("variant"):
            return cached["variant"]

        seed = f"{user_id}:{session_id}"
        bucket = int(hashlib.md5(seed.encode()).hexdigest(), 16) % 1000 / 1000.0
        cumulative = 0.0
        variant = ABVariant.HYBRID.value
        for name, share in EXPERIMENT_SPLIT.items():
            cumulative += share
            if bucket <= cumulative:
                variant = name
                break

        self._redis.set_json(key, {"variant": variant}, ttl=86400 * 7)
        return variant

    def blend_weights(self, variant: str) -> Dict[str, float]:
        return VARIANT_WEIGHTS.get(variant, VARIANT_WEIGHTS[ABVariant.HYBRID.value])

    def algorithm_label(self, variant: str) -> str:
        if variant == ABVariant.CB.value:
            return RecAlgorithm.CONTENT_BASED.value
        if variant == ABVariant.CF.value:
            return RecAlgorithm.USER_CF.value
        return RecAlgorithm.HYBRID.value