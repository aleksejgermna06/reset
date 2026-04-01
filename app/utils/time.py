from datetime import datetime, timezone
import os
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)

def _safe_make_jpg(img: Image.Image) -> Image.Image:
    # Convert to RGB for consistent JPEG encoding.
    if img.mode not in ("RGB",):
        return img.convert("RGB")
    return img


def create_thumbnail(
    input_path: str,
    output_path: str,
    size: Tuple[int, int] = (512, 512),
    quality: int = 85,
) -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with Image.open(input_path) as img:
        img = _safe_make_jpg(img)
        img.thumbnail(size, Image.Resampling.LANCZOS)
        img.save(output_path, format="JPEG", quality=quality, optimize=True)


def create_web_compressed(
    input_path: str,
    output_path: str,
    max_size: Tuple[int, int] = (1280, 1280),
    quality: int = 80,
) -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with Image.open(input_path) as img:
        img = _safe_make_jpg(img)
        img.thumbnail(max_size, Image.Resampling.LANCZOS)
        img.save(output_path, format="JPEG", quality=quality, optimize=True, progressive=True)


def nsfw_check_stub(_image_path: str) -> bool:
    # TODO: Replace with real NSFW / content moderation model.
    return False


def analyze_primary_diseases_stub(
    image_path: str,
    care_conditions: Optional[Dict[str, Any]] = None,
) -> Tuple[List[str], str]:
    """
    Lightweight placeholder "ML" analysis.
    Returns (primary_diseases, short_report).
    """
    with Image.open(image_path) as img:
        img = _safe_make_jpg(img)
        small = img.resize((64, 64), Image.Resampling.BILINEAR)
        pixels = list(small.getdata())

    total = len(pixels) or 1
    avg_r = sum(p[0] for p in pixels) / total
    avg_g = sum(p[1] for p in pixels) / total
    avg_b = sum(p[2] for p in pixels) / total

    primary: List[str] = []
    report_parts: List[str] = []

    if avg_g < 70:
        primary.append("Дефицит света (предположительно)")
        report_parts.append("По визуальным признакам зелёная часть растения выглядит ослабленной.")
    if avg_r > avg_g + 20:
        primary.append("Стресс растения / возможное ухудшение условий (предположительно)")
        report_parts.append("Отмечается повышенная доля тёплых тонов на изображении.")
    if avg_b > avg_g + 20:
        primary.append("Возможное переувлажнение/холодный стресс (предположительно)")
        report_parts.append("Доминируют холодные оттенки; возможно, условия полива/температуры неблагоприятны.")

    if not primary:
        primary = ["Не удалось уверенно определить заболевание по этому фото (предварительно)"]
        report_parts.append("Для более точного вывода требуется фото листьев ближе и при хорошем освещении.")

    if care_conditions:
        # care_conditions is free-form; keep it short.
        for k in ("light", "watering", "soil", "полив", "свет", "грунт"):
            if k in care_conditions and care_conditions[k]:
                report_parts.append(f"Условия от клиента ({k}): {care_conditions[k]}")
                break

    short_report = " ".join(report_parts)
    return primary[:3], short_report

