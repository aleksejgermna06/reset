from __future__ import annotations

from typing import Any, Dict, List, Optional

import numpy as np


class CollaborativeFilteringRecommender:
    """User-based и Item-based CF на ALS-факторах из Redis."""

    def __init__(self, redis_cache):
        self._redis = redis_cache

    def user_based_plants(
        self,
        user_id: int,
        plant_catalog: List[dict],
        limit: int = 8,
    ) -> List[dict]:
        user_factors = self._redis.hget_factor("als:user_factors", str(user_id))
        if not user_factors:
            return []

        plant_index = {str(p["id"]): p for p in plant_catalog}
        item_factors_map = self._load_item_factors(list(plant_index.keys()))
        scores = []
        u = np.array(user_factors)
        for plant_id, plant in plant_index.items():
            iv = item_factors_map.get(plant_id)
            if not iv:
                continue
            score = float(np.dot(u, np.array(iv)))
            scores.append({**plant, "score": round(score, 4), "algorithm": "user_cf"})

        scores.sort(key=lambda x: x["score"], reverse=True)
        return scores[:limit]

    def item_based_treatments(
        self,
        disease_label: str,
        treatments: List[dict],
        limit: int = 6,
    ) -> List[dict]:
        query_key = self._normalize_disease_key(disease_label)
        query_factors = self._redis.hget_factor("als:item_factors", query_key)
        if not query_factors:
            return sorted(
                treatments,
                key=lambda t: t.get("success_rate", 0),
                reverse=True,
            )[:limit]

        q = np.array(query_factors)
        scored = []
        for t in treatments:
            key = self._normalize_disease_key(t.get("disease_label", ""))
            factors = self._redis.hget_factor("als:item_factors", key)
            if not factors:
                continue
            sim = float(np.dot(q, np.array(factors)))
            score = 0.6 * sim + 0.4 * float(t.get("success_rate", 0))
            scored.append({**t, "score": round(score, 4), "algorithm": "item_cf"})

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:limit]

    def _load_item_factors(self, plant_ids: List[str]) -> Dict[str, list]:
        result = {}
        for pid in plant_ids:
            f = self._redis.hget_factor("als:item_factors", f"plant:{pid}")
            if f:
                result[pid] = f
        return result

    @staticmethod
    def _normalize_disease_key(label: str) -> str:
        return "disease:" + (label or "unknown").strip().lower().replace(" ", "_")
