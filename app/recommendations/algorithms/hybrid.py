from __future__ import annotations

from typing import Any, Dict, List


class HybridRecommender:
    """Слияние CB + CF с весами A/B варианта."""

    def merge_plants(
        self,
        cb_list: List[dict],
        cf_list: List[dict],
        weights: Dict[str, float],
        limit: int = 8,
    ) -> List[dict]:
        merged: Dict[str, dict] = {}

        for item in cb_list:
            key = str(item.get("id"))
            merged[key] = {**item, "score": item.get("score", 0) * weights.get("cb", 0.35)}

        for item in cf_list:
            key = str(item.get("id"))
            cf_score = item.get("score", 0) * weights.get("user_cf", 0.35)
            if key in merged:
                merged[key]["score"] = round(merged[key]["score"] + cf_score, 4)
                merged[key]["algorithm"] = "hybrid"
            else:
                merged[key] = {**item, "score": round(cf_score, 4), "algorithm": "hybrid"}

        result = sorted(merged.values(), key=lambda x: x["score"], reverse=True)
        return result[:limit]

    def merge_treatments(
        self,
        cb_treatments: List[dict],
        item_cf: List[dict],
        weights: Dict[str, float],
        limit: int = 6,
    ) -> List[dict]:
        merged: Dict[str, dict] = {}
        for t in item_cf:
            key = str(t.get("id", t.get("disease_label")))
            merged[key] = {**t, "score": t.get("score", 0) * weights.get("item_cf", 0.3)}
        for t in cb_treatments:
            key = str(t.get("id", t.get("disease_label")))
            s = t.get("success_rate", 0) * weights.get("cb", 0.35)
            if key in merged:
                merged[key]["score"] = round(merged[key]["score"] + s, 4)
            else:
                merged[key] = {**t, "score": round(s, 4), "algorithm": "hybrid"}
        return sorted(merged.values(), key=lambda x: x["score"], reverse=True)[:limit]
