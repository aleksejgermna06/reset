"""Tests for recommendation algorithms."""
from app.recommendations.algorithms.content_based import ContentBasedRecommender
from app.recommendations.ab_testing import ABTestService, ABVariant


def test_content_based_orders_by_similarity():
    cb = ContentBasedRecommender()
    plants = [
        {"id": 1, "species": "tomato", "disease_label": "blight", "care_profile": {}, "popularity_score": 0.1},
        {"id": 2, "species": "rose", "disease_label": "", "care_profile": {}, "popularity_score": 0.9},
    ]
    ctx = {"species": "tomato", "disease_label": "blight", "care_conditions": {}}
    result = cb.recommend_plants(plants, ctx, limit=2)
    assert result[0]["id"] == 1


def test_ab_variant_weights():
    from app.recommendations.ab_testing import VARIANT_WEIGHTS
    w = VARIANT_WEIGHTS[ABVariant.HYBRID.value]
    assert abs(sum(w.values()) - 1.0) < 0.01
