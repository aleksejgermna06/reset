from __future__ import annotations

from typing import Any, Dict, List

from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


class ContentBasedRecommender:
    """Похожие партнёрские растения по ML-меткам и условиям ухода."""

    def recommend_plants(
        self,
        plants: List[dict],
        context: Dict[str, Any],
        limit: int = 8,
    ) -> List[dict]:
        if not plants:
            return []

        query_vec = self._context_vector(context)
        scored = []
        for plant in plants:
            plant_vec = self._plant_vector(plant)
            sim = float(cosine_similarity([query_vec], [plant_vec])[0][0])
            score = 0.7 * sim + 0.3 * float(plant.get("popularity_score", 0))
            scored.append({**plant, "score": round(score, 4), "algorithm": "cb"})

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:limit]

    def _context_vector(self, ctx: Dict[str, Any]) -> np.ndarray:
        species = (ctx.get("species") or "").lower()
        disease = (ctx.get("disease_label") or "").lower()
        care = ctx.get("care_conditions") or {}
        return np.array([
            hash(species) % 1000 / 1000.0,
            hash(disease) % 1000 / 1000.0,
            hash(str(care.get("light", ""))) % 1000 / 1000.0,
            hash(str(care.get("watering", ""))) % 1000 / 1000.0,
            hash(str(care.get("soil", ""))) % 1000 / 1000.0,
            float(ctx.get("ml_confidence", 0.5)),
        ])

    def _plant_vector(self, plant: dict) -> np.ndarray:
        care = plant.get("care_profile") or {}
        return np.array([
            hash((plant.get("species") or "").lower()) % 1000 / 1000.0,
            hash((plant.get("disease_label") or "").lower()) % 1000 / 1000.0,
            hash(str(care.get("light", ""))) % 1000 / 1000.0,
            hash(str(care.get("watering", ""))) % 1000 / 1000.0,
            hash(str(care.get("soil", ""))) % 1000 / 1000.0,
            float(plant.get("popularity_score", 0)),
        ])
