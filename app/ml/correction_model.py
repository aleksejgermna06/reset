from __future__ import annotations

import json
import logging
import os
from collections import Counter, defaultdict
from datetime import datetime
from typing import Dict, Iterable, List, Tuple


logger = logging.getLogger(__name__)


def _model_path() -> str:
    base = os.path.join(os.path.dirname(__file__), "model_weights")
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, "correction_overrides.json")


def load_correction_model() -> dict:
    path = _model_path()
    if not os.path.exists(path):
        return {"version": 1, "trained_at": None, "by_signature": {}, "by_top_prediction": {}}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logger.warning("Failed to load correction model: %s", e)
        return {"version": 1, "trained_at": None, "by_signature": {}, "by_top_prediction": {}}


def save_correction_model(payload: dict) -> str:
    path = _model_path()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    return path


def _signature(labels: Iterable[str]) -> str:
    cleaned = [str(x).strip() for x in labels if str(x).strip()]
    return " | ".join(cleaned[:3])


def train_correction_model(examples: List[dict], min_support: int = 1) -> dict:
    by_signature: Dict[str, Counter] = defaultdict(Counter)
    by_top_prediction: Dict[str, Counter] = defaultdict(Counter)

    for ex in examples:
        ai_predictions = ex.get("ai_predictions") or []
        expert_label = (ex.get("expert_label") or "").strip()
        if not expert_label:
            continue

        labels = []
        for item in ai_predictions:
            if isinstance(item, dict):
                label = (item.get("label") or "").strip()
            else:
                label = str(item).strip()
            if label:
                labels.append(label)

        if not labels:
            continue

        sign = _signature(labels)
        top_label = labels[0]
        by_signature[sign][expert_label] += 1
        by_top_prediction[top_label][expert_label] += 1

    def _normalize(mapping: Dict[str, Counter]) -> Dict[str, dict]:
        normalized: Dict[str, dict] = {}
        for key, counts in mapping.items():
            filtered = {label: cnt for label, cnt in counts.items() if cnt >= min_support}
            if not filtered:
                continue
            total = sum(filtered.values())
            best_label, best_count = max(filtered.items(), key=lambda x: x[1])
            normalized[key] = {
                "counts": filtered,
                "best_label": best_label,
                "best_ratio": round(best_count / total, 6) if total else 0.0,
                "support": total,
            }
        return normalized

    return {
        "version": 1,
        "trained_at": datetime.utcnow().isoformat(),
        "examples_count": len(examples),
        "by_signature": _normalize(by_signature),
        "by_top_prediction": _normalize(by_top_prediction),
    }


def apply_correction_model(predictions: List[Tuple[str, float]], top_k: int = 3) -> List[Tuple[str, float]]:
    if not predictions:
        return predictions

    model = load_correction_model()
    by_signature = model.get("by_signature") or {}
    by_top_prediction = model.get("by_top_prediction") or {}

    labels = [label for label, _ in predictions]
    sign = _signature(labels)
    top_label = labels[0]
    top_conf = max(float(predictions[0][1]), 0.01)

    learned = by_signature.get(sign) or by_top_prediction.get(top_label)
    if not learned:
        return predictions

    best_label = learned.get("best_label")
    support = int(learned.get("support", 0))
    ratio = float(learned.get("best_ratio", 0.0))
    if not best_label or support <= 0:
        return predictions

    # Confident learned override/boost. We do not discard the CNN output, only rerank.
    learned_score = min(0.995, max(top_conf, 0.55 + min(ratio, 0.4)) + min(support, 10) * 0.01)
    merged: Dict[str, float] = {label: float(score) for label, score in predictions}
    merged[best_label] = max(merged.get(best_label, 0.0), learned_score)

    corrected = sorted(merged.items(), key=lambda x: x[1], reverse=True)
    return corrected[:top_k]

