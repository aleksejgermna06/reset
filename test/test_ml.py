"""Тест ML-классификатора (требует TensorFlow и файл весов модели)."""
import os
import tempfile

import pytest
from PIL import Image


@pytest.fixture()
def leaf_image():
    img = Image.new("RGB", (300, 300), (60, 140, 60))
    path = os.path.join(tempfile.gettempdir(), "test_leaf.jpg")
    img.save(path)
    return path


def test_classifier_returns_top3(leaf_image):
    from app.ml.model import get_classifier
    results = get_classifier().predict(leaf_image, top_k=3)
    assert len(results) == 3
    probs = [p for _, p in results]
    assert all(0.0 <= p <= 1.0 for p in probs)
    assert probs == sorted(probs, reverse=True)
    assert sum(probs) <= 1.0 + 1e-6
