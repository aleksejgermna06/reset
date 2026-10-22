import logging
from typing import List, Optional, Tuple

from PIL import Image

logger = logging.getLogger(__name__)


def create_thumbnail(
    input_path: str, output_path: str, size: Tuple[int, int] = (300, 300)
):
    with Image.open(input_path) as img:
        img.thumbnail(size, Image.Resampling.LANCZOS)
        img.save(output_path, "JPEG", quality=85)


def create_web_compressed(input_path: str, output_path: str, quality: int = 88):
    with Image.open(input_path) as img:
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        img.save(output_path, "JPEG", quality=quality, optimize=True)


def nsfw_check_stub(image_path: str) -> bool:
    return False


def analyze_primary_diseases_stub(
    image_path: str, care_conditions: Optional[dict] = None
) -> Tuple[List[str], str]:
    from app.ml import get_classifier
    from app.ml.correction_model import apply_correction_model

    try:
        classifier = get_classifier()
        predictions = classifier.predict(image_path, top_k=3)
        predictions = apply_correction_model(predictions, top_k=3)

        if not predictions:
            return [
                "Не удалось определить"
            ], "Модель не смогла классифицировать изображение"

        diseases = [disease for disease, confidence in predictions if confidence > 0.3]

        if not diseases:
            diseases = [predictions[0][0]]

        report_lines = ["Результаты анализа с использованием нейронной сети:", ""]

        for disease, confidence in predictions:
            report_lines.append(f"• {disease}: {confidence:.2%} уверенности")

        if care_conditions:
            report_lines.append("")
            report_lines.append(f"Условия содержания:")
            report_lines.append(
                f"  - Освещение: {care_conditions.get('light', 'не указано')}"
            )
            report_lines.append(
                f"  - Полив: {care_conditions.get('watering', 'не указано')}"
            )
            report_lines.append(
                f"  - Грунт: {care_conditions.get('soil', 'не указано')}"
            )

        report = "\n".join(report_lines)

        return diseases, report

    except Exception as e:
        logger.error(f"ML analysis failed: {e}")
        return ["Ошибка анализа"], f"Не удалось проанализировать изображение: {str(e)}"
