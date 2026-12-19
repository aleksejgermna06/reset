from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Iterable, List, Optional, Tuple


SEASONS: Dict[str, Tuple[int, int, int]] = {
    "winter": (12, 2, 1),
    "spring": (3, 5, 4),
    "summer": (6, 8, 7),
    "autumn": (9, 11, 10),
}

TYPICAL_TEMPS_C: Dict[str, float] = {
    "winter": 0.0,
    "spring": 10.0,
    "summer": 25.0,
    "autumn": 12.0,
}

TYPICAL_HUMIDITY_PCT: Dict[str, float] = {
    "winter": 70.0,
    "spring": 60.0,
    "summer": 50.0,
    "autumn": 65.0,
}


def get_season_for_date(dt: datetime) -> str:
    month = dt.month
    if month in (12, 1, 2):
        return "winter"
    if month in (3, 4, 5):
        return "spring"
    if month in (6, 7, 8):
        return "summer"
    return "autumn"


def _collapse_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def normalize_disease_label(
    diagnosis_text: str,
    *,
    directory_disease_names: Optional[Iterable[str]] = None,
) -> str:

    if not diagnosis_text:
        return ""

    text = str(diagnosis_text)
    first_line = text.splitlines()[0]
    first_part = first_line.split("(")[0]
    first_part = first_part.split(";")[0]
    first_part = first_part.split(":")[0]
    first_part = _collapse_ws(first_part)

    if directory_disease_names:
        matches: List[str] = []
        lowered = first_part.lower()
        for name in directory_disease_names:
            if not name:
                continue
            if name.lower() in lowered:
                matches.append(name)
        if matches:
            return max(matches, key=len).strip()

    return first_part[:120]


@dataclass(frozen=True)
class DiseaseRisk:
    disease: str
    risk_score: float
    relative_to_avg: float


class SeasonalOutbreakModel:

    def __init__(
        self,
        *,
        smoothing_alpha: float = 1.0,
        season_days_back: int = 730,
    ):
        self.alpha = smoothing_alpha
        self.season_days_back = season_days_back

    def predict_from_counts(
        self,
        *,
        overall_counts: Dict[str, int],
        season_counts: Dict[str, Dict[str, int]],
        season: str,
        temperature_c: Optional[float] = None,
        humidity_pct: Optional[float] = None,
        top_n: int = 5,
    ) -> List[DiseaseRisk]:
        diseases = list(overall_counts.keys())
        if not diseases:
            return []

        total_overall = sum(overall_counts.values())
        num_diseases = len(diseases)

        season_map = season_counts.get(season, {}) or {}
        total_in_season = sum(season_map.values())

        weather_modifier = self._weather_modifier(
            season=season,
            temperature_c=temperature_c,
            humidity_pct=humidity_pct,
        )

        items: List[DiseaseRisk] = []
        for disease in diseases:
            c_season = season_map.get(disease, 0)
            if c_season <= 0:
                continue

            p_season = (c_season + self.alpha) / (total_in_season + self.alpha * num_diseases)

            p_overall = (overall_counts[disease] + self.alpha) / (total_overall + self.alpha * num_diseases)

            relative = p_season / max(p_overall, 1e-12)
            risk_score = float(relative) * float(weather_modifier)
            items.append(
                DiseaseRisk(
                    disease=disease,
                    risk_score=risk_score,
                    relative_to_avg=relative,
                )
            )

        items.sort(key=lambda x: x.risk_score, reverse=True)
        return items[:top_n]

    def _weather_modifier(
        self,
        *,
        season: str,
        temperature_c: Optional[float],
        humidity_pct: Optional[float],
    ) -> float:

        modifier = 1.0

        if temperature_c is not None:
            typical = TYPICAL_TEMPS_C.get(season, 15.0)
            diff = abs(float(temperature_c) - typical)
            modifier *= max(0.7, min(1.3, 1.0 + (30.0 - diff) / 300.0))

        if humidity_pct is not None:
            typical_h = TYPICAL_HUMIDITY_PCT.get(season, 60.0)
            diff_h = abs(float(humidity_pct) - typical_h)
            modifier *= max(0.7, min(1.3, 1.0 + (30.0 - diff_h) / 400.0))

        return float(max(0.5, min(1.5, modifier)))

