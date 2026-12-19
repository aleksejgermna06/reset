import logging
import os
import tempfile
from functools import wraps
from time import time
from typing import Optional, Tuple

from flask_socketio import emit
from celery.signals import worker_process_init
from PIL import UnidentifiedImageError
from prometheus_client import Counter, Gauge, Histogram

from app import db
from app.celery_app import celery
from app.core.error_handlers.error_code import ErrorCode
from app.core.error_handlers.service_error import ServiceError
from app.utils.photo_processing import (
    analyze_primary_diseases_stub,
    create_thumbnail,
    create_web_compressed,
    nsfw_check_stub,
)
from app.utils.s3_storage import (
    build_public_url,
    ensure_bucket_exists,
    parse_s3_url,
    s3_client,
    s3_settings,
)


@worker_process_init.connect
def _preload_ml_model(**_kwargs):
    if os.getenv("ML_PRELOAD", "false").lower() != "true":
        return
    try:
        from app.ml import get_classifier

        get_classifier()
        logger.info("ML model preloaded in worker process")
    except Exception as e:
        logger.warning("ML model preload failed: %s", e)


celery_tasks_total = Counter(
    "celery_tasks_total", "Total Celery tasks processed", ["task_name"]
)
celery_tasks_duration = Histogram(
    "celery_tasks_duration_seconds", "Duration of Celery tasks", ["task_name"]
)
celery_tasks_active = Gauge("celery_tasks_active", "Active Celery tasks", ["task_name"])

logger = logging.getLogger(__name__)


def track_celery_task(task_func):
    @wraps(task_func)
    def wrapper(*args, **kwargs):
        task_name = task_func.__name__
        celery_tasks_active.labels(task_name=task_name).inc()

        start_time = time()
        try:
            result = task_func(*args, **kwargs)
            celery_tasks_total.labels(task_name=task_name).inc()
            return result
        finally:
            duration = time() - start_time
            celery_tasks_duration.labels(task_name=task_name).observe(duration)
            celery_tasks_active.labels(task_name=task_name).dec()

    return wrapper


def _download_image_source(url: str) -> Tuple[str, Optional[Tuple[str, str]]]:
    bucket, key = parse_s3_url(url)
    if bucket and key:
        tmp = tempfile.NamedTemporaryFile(
            suffix=os.path.splitext(key)[1] or ".jpg", delete=False
        )
        tmp.close()
        s3_client().download_file(bucket, key, tmp.name)
        return tmp.name, (bucket, key)
    raise ServiceError(code=ErrorCode.S3_ONLY)


def _upload_processed_to_s3(
    request_id: int, file_stem: str, thumb_path: str, web_path: str
) -> Tuple[str, str]:
    cfg = s3_settings()
    ensure_bucket_exists()
    client = s3_client()
    thumb_key = f"thumbnails/requests/{request_id}/{file_stem}_thumb.jpg"
    web_key = f"web/requests/{request_id}/{file_stem}_web.jpg"
    client.upload_file(
        thumb_path, cfg["bucket"], thumb_key, ExtraArgs={"ContentType": "image/jpeg"}
    )
    client.upload_file(
        web_path, cfg["bucket"], web_key, ExtraArgs={"ContentType": "image/jpeg"}
    )
    return build_public_url(cfg["bucket"], thumb_key), build_public_url(
        cfg["bucket"], web_key
    )


@celery.task(
    bind=True,
    autoretry_for=(Exception,),
    dont_autoretry_for=(UnidentifiedImageError, OSError, ValueError),
    retry_backoff=5,
    retry_backoff_max=60,
    retry_kwargs={"max_retries": 2},
)
@track_celery_task
def process_request_photo(self, photo_id: int) -> dict:
    from app.models.request import Request
    from app.models.request_photo import RequestPhoto
    from app.run import socketio
    from app.uploads.enums.photo_ml_status_enum import PhotoMlStatus

    photo: Optional[RequestPhoto] = RequestPhoto.query.get(photo_id)

    try:
        photo.ml_status = PhotoMlStatus.PROCESSING
        db.session.commit()

        request: Request = photo.request or Request.query.get(
            photo.diagnostic_request_id
        )
        care_conditions = request.care_conditions if request else None

        raw_path, source_object = _download_image_source(photo.s3_url)
        if not os.path.exists(raw_path):
            raise FileNotFoundError(f"Image not found: {raw_path}")

        raw_filename = os.path.basename(raw_path)
        file_stem, _ext = os.path.splitext(raw_filename)

        thumb_tmp = tempfile.NamedTemporaryFile(suffix="_thumb.jpg", delete=False)
        thumb_path = thumb_tmp.name
        thumb_tmp.close()

        web_tmp = tempfile.NamedTemporaryFile(suffix="_web.jpg", delete=False)
        web_path = web_tmp.name
        web_tmp.close()

        create_thumbnail(raw_path, thumb_path)
        create_web_compressed(raw_path, web_path)

        nsfw_enabled = os.getenv("ENABLE_NSFW_CHECK", "false").lower() == "true"
        _is_nsfw = nsfw_check_stub(raw_path) if nsfw_enabled else False

        primary_diseases, analysis_report = analyze_primary_diseases_stub(
            image_path=web_path,
            care_conditions=care_conditions,
        )

        if _is_nsfw:
            primary_diseases = ["Нецелевой/невалидный контент (NSFW предположительно)"]
            analysis_report = "Обнаружены признаки нецелевого/невалидного контента; требуется ручная проверка."

        uploaded_thumb_url, uploaded_web_url = _upload_processed_to_s3(
            request_id=photo.diagnostic_request_id,
            file_stem=file_stem,
            thumb_path=thumb_path,
            web_path=web_path,
        )
        photo.thumbnail_url = uploaded_thumb_url
        photo.primary_diseases = primary_diseases
        photo.analysis_report = analysis_report
        photo.ml_status = PhotoMlStatus.DONE

        for temp_file in [raw_path, thumb_path, web_path]:
            try:
                os.remove(temp_file)
            except OSError:
                pass

        db.session.commit()

        try:
            from app.recommendations.tasks import invalidate_recommendation_cache

            invalidate_recommendation_cache.delay(
                request_id=photo.diagnostic_request_id,
                user_id=photo.request.client_id,
            )
        except Exception:
            pass

        try:
            socketio.emit(
                "photo_processed",
                {
                    "photo_id": photo_id,
                    "request_id": photo.diagnostic_request_id,
                    "status": "success",
                    "diseases": primary_diseases,
                    "thumbnail_url": photo.thumbnail_url,
                    "ml_status": "DONE",
                },
                room=f"user_{photo.request.client_id}",
            )

            socketio.emit(
                "photo_updated",
                {
                    "photo_id": photo_id,
                    "request_id": photo.diagnostic_request_id,
                    "status": "processed",
                },
                room=f"request_{photo.diagnostic_request_id}",
            )
        except Exception as emit_error:
            logger.warning("Socket notification failed for photo %s: %s", photo_id, emit_error)

        return {"status": "success", "photo_id": photo_id, "diseases": primary_diseases}

    except UnidentifiedImageError:
        photo.ml_status = PhotoMlStatus.FAILED
        photo.analysis_report = (
            "Невозможно распознать изображение (невалидный формат/повреждение)."
        )
        db.session.commit()
        return {"error": "Invalid image format", "photo_id": photo_id}
    except Exception as e:
        photo.ml_status = PhotoMlStatus.FAILED
        photo.analysis_report = f"Ошибка обработки изображения: {str(e)}"
        db.session.commit()
        raise
