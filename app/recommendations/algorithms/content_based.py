from __future__ import annotations

from typing import Any, Dict, List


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

        scored = []
        for plant in plants:
            sim = self._calculate_similarity(plant, context)
            score = 0.8 * sim + 0.2 * float(plant.get("popularity_score", 0))
            scored.append({**plant, "score": round(score, 4), "algorithm": "cb"})

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:limit]

    def _calculate_similarity(self, plant: dict, context: Dict[str, Any]) -> float:
        """Явно считает, насколько растение подходит под контекст."""
        matches = 0
        total_checks = 0
        plant_species = (plant.get("species") or "").lower()
        ctx_species = (context.get("species") or "").lower()
        total_checks += 1
        if plant_species and plant_species == ctx_species:
            matches += 1
        plant_disease = (plant.get("disease_label") or "").lower()
        ctx_disease = (context.get("disease_label") or "").lower()
        total_checks += 1
        if plant_disease and plant_disease == ctx_disease:
            matches += 1
        if not ctx_species and not ctx_disease:
            return 0.0

        return matches / total_checks