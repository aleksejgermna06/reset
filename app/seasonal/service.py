from __future__ import annotations

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

from app import db
from app.models.diagnosis import Diagnosis
from app.models.directory_diseases import DirectoryDisease

from .model import DiseaseRisk, SeasonalOutbreakModel, get_season_for_date, normalize_disease_label


class SeasonalOutbreakService:
    def __init__(self):
        self._directory_disease_names: Optional[List[str]] = None

    def _load_directory_disease_names(self) -> List[str]:
        if self._directory_disease_names is None:
            names = DirectoryDisease.query.with_entities(DirectoryDisease.name).all()
            self._directory_disease_names = [n for (n,) in names if n]
        return self._directory_disease_names

    def _get_disease_label(self, diagnosis_text: str) -> str:
        names = self._load_directory_disease_names()
        return normalize_disease_label(diagnosis_text, directory_disease_names=names)

    def get_forecast(
        self,
        *,
        top_n: int = 5,
        temperature_c: Optional[float] = None,
        humidity_pct: Optional[float] = None,
        season_days_back: int = 730,
    ) -> Dict:
        now = datetime.utcnow()
        season = get_season_for_date(now)

        cutoff = now - timedelta(days=season_days_back)
        diagnoses = (
            Diagnosis.query.filter(Diagnosis.created_at >= cutoff)
            .order_by(Diagnosis.created_at.desc())
            .all()
        )

        overall_counts: Dict[str, int] = {}
        season_counts: Dict[str, Dict[str, int]] = {"winter": {}, "spring": {}, "summer": {}, "autumn": {}}
        for d in diagnoses:
            if not d.diagnosis_text:
                continue
            disease = self._get_disease_label(d.diagnosis_text)
            if not disease:
                continue
            overall_counts[disease] = overall_counts.get(disease, 0) + 1
            s = get_season_for_date(d.created_at)
            season_map = season_counts.setdefault(s, {})
            season_map[disease] = season_map.get(disease, 0) + 1

        model = SeasonalOutbreakModel(season_days_back=season_days_back)
        items: List[DiseaseRisk] = model.predict_from_counts(
            overall_counts=overall_counts,
            season_counts=season_counts,
            season=season,
            temperature_c=temperature_c,
            humidity_pct=humidity_pct,
            top_n=top_n,
        )

        return {
            "as_of": now.isoformat(),
            "season": season,
            "items": [
                {
                    "disease": it.disease,
                    "risk_score": round(it.risk_score, 4),
                    "relative_to_avg": round(it.relative_to_avg, 4),
                }
                for it in items
            ],
        }

    def get_trends(
        self,
        *,
        last_30_days: int = 30,
        top_n: int = 5,
        min_prev_count: int = 0,
    ) -> Dict:
        now = datetime.utcnow()
        prev_start = now - timedelta(days=2 * last_30_days)
        last_start = now - timedelta(days=last_30_days)

        diagnoses = (
            Diagnosis.query.filter(Diagnosis.created_at >= prev_start)
            .order_by(Diagnosis.created_at.desc())
            .all()
        )

        last_counts: Dict[str, int] = {}
        prev_counts: Dict[str, int] = {}

        for d in diagnoses:
            if not d.diagnosis_text:
                continue
            disease = self._get_disease_label(d.diagnosis_text)
            if not disease:
                continue

            if d.created_at >= last_start:
                last_counts[disease] = last_counts.get(disease, 0) + 1
            else:
                prev_counts[disease] = prev_counts.get(disease, 0) + 1

        all_diseases = set(last_counts.keys()) | set(prev_counts.keys())
        eps = 1.0
        items = []
        for disease in all_diseases:
            c_last = last_counts.get(disease, 0)
            c_prev = prev_counts.get(disease, 0)
            if c_last <= 0 and c_prev <= 0:
                continue
            if c_prev < min_prev_count:
                continue
            growth_pct = ((c_last + eps) / (c_prev + eps) - 1.0) * 100.0
            items.append(
                {
                    "disease": disease,
                    "count_last": c_last,
                    "count_prev": c_prev,
                    "growth_pct": growth_pct,
                }
            )

        items.sort(key=lambda x: x["growth_pct"], reverse=True)
        return {
            "as_of": now.isoformat(),
            "period": {
                "last_30d_start": last_start.isoformat(),
                "last_30d_end": now.isoformat(),
                "prev_30d_start": prev_start.isoformat(),
                "prev_30d_end": last_start.isoformat(),
            },
            "items": items[:top_n],
        }

    def get_home_news(
        self,
        *,
        limit: int = 8,
        temperature_c: Optional[float] = None,
        humidity_pct: Optional[float] = None,
    ) -> Dict:
        forecast = self.get_forecast(
            top_n=max(3, min(limit, 6)),
            temperature_c=temperature_c,
            humidity_pct=humidity_pct,
        )
        trends = self.get_trends(top_n=max(3, min(limit, 6)))

        news_items: List[Dict] = []

        for it in forecast["items"][:3]:
            news_items.append(
                {
                    "type": "seasonal_forecast",
                    "title": f"Возможны вспышки: {it['disease']}",
                    "description": f"Риск для текущего сезона: {it['risk_score']}× выше среднего.",
                    "disease": it["disease"],
                    "score": it["risk_score"],
                    "created_at": forecast["as_of"],
                }
            )

        for it in trends["items"][:3]:
            sign = "+" if it["growth_pct"] >= 0 else ""
            news_items.append(
                {
                    "type": "trend",
                    "title": f"Тренд: {it['disease']} становится чаще",
                    "description": f"За последний месяц: {sign}{round(it['growth_pct'], 1)}%.",
                    "disease": it["disease"],
                    "score": it["growth_pct"],
                    "created_at": trends["as_of"],
                }
            )

        news_items.sort(key=lambda x: (0 if x["type"] == "seasonal_forecast" else 1, -float(x["score"])))
        return {
            "as_of": datetime.utcnow().isoformat(),
            "items": news_items[:limit],
        }

