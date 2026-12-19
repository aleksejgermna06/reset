from __future__ import annotations

from typing import Any, Dict, List


class ExpertRecommender:
    """Ранжирование экспертов по релевантности болезни и успешным кейсам."""

    def rank(
        self,
        experts: List[dict],
        context: Dict[str, Any],
        expert_features: Dict[int, Dict[str, Any]],
        limit: int = 10,
    ) -> List[dict]:
        target_disease = (context.get("disease_label") or "").lower()
        target_species = (context.get("species") or "").lower()
        scored = []

        for expert in experts:
            eid = expert["id"]
            feats = expert_features.get(eid, {})
            top_disease = (feats.get("top_disease") or "").lower()
            disease_match = 1.0 if target_disease and target_disease in top_disease else 0.3
            species_match = 0.2 if target_species and target_species in (expert.get("specialization") or "").lower() else 0.0

            score = (
                0.45 * float(expert.get("rating", 0)) / 5.0
                + 0.25 * disease_match
                + 0.15 * min(feats.get("completed_cases", 0) / 20.0, 1.0)
                + 0.10 * species_match
                + 0.05 * min(feats.get("success_rate", 0), 1.0)
            )
            scored.append({
                **expert,
                "score": round(score, 4),
                "algorithm": "expert_cf",
                "match_reason": self._reason(target_disease, top_disease, {**feats, "rating": expert.get("rating", 0)}),
            })

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:limit]

    @staticmethod
    def _reason(target: str, top_disease: str, feats: dict) -> str:
        if target and target in top_disease:
            return f"Опыт с похожими случаями ({feats.get('completed_cases', 0)} завершённых)"
        if feats.get("completed_cases", 0) > 5:
            return "Высокий опыт по завершённым кейсам"
        if float(feats.get("rating", 0) or 0) >= 4.0:
            return "Высокий рейтинг клиентов"
        return "Подходит по профилю и доступности"
