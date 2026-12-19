from __future__ import annotations

from typing import Any, Dict, List


class ContextualChecklistRecommender:
    """Контекстные чек-листы лечения по болезни, виду и условиям."""

    def recommend(
        self,
        checklists: List[dict],
        context: Dict[str, Any],
        limit: int = 3,
    ) -> List[dict]:
        disease = (context.get("disease_label") or "").lower()
        species = (context.get("species") or "").lower()
        care = context.get("care_conditions") or {}
        tags = {t.lower() for t in (care.get("tags") or [])}
        for k, v in care.items():
            if v:
                tags.add(str(v).lower())

        scored = []
        for cl in checklists:
            cl_disease = (cl.get("disease_label") or "").lower()
            cl_species = (cl.get("species") or "").lower()
            cl_tags = {t.lower() for t in (cl.get("context_tags") or [])}

            disease_sim = 1.0 if disease and disease in cl_disease else 0.2
            species_sim = 1.0 if species and species == cl_species else 0.4
            tag_overlap = len(tags & cl_tags) / max(len(tags | cl_tags), 1)

            score = (
                0.45 * disease_sim
                + 0.25 * species_sim
                + 0.20 * tag_overlap
                + 0.10 * float(cl.get("success_rate", 0))
            )
            scored.append({**cl, "score": round(score, 4), "algorithm": "contextual"})

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:limit]
