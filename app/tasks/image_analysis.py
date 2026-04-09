import os
import tempfile
from typing import Optional, Tuple

from PIL import UnidentifiedImageError

from app import db, create_app
from app.celery_app import celery
from app.core.error_handlers.error_code import ErrorCode
from app.core.error_handlers.service_error import ServiceError
from app.models.request_photo import RequestPhoto
from app.models.request import Request
from app.models.enums import PhotoMlStatus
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


def _download_image_source(url: str) -> Tuple[str, Optional[Tuple[str, str]]]:
    bucket, key = parse_s3_url(url)
    if bucket and key:
        tmp = tempfile.NamedTemporaryFile(suffix=os.path.splitext(key)[1] or ".jpg", delete=False)
        tmp.close()
        s3_client().download_file(bucket, key, tmp.name)
        return tmp.name, (bucket, key)
    raise ServiceError(code=ErrorCode.S3_ONLY)


def _upload_processed_to_s3(request_id: int, file_stem: str, thumb_path: str, web_path: str) -> Tuple[str, str]:
    cfg = s3_settings()
    ensure_bucket_exists()
    client = s3_client()
    thumb_key = f"thumbnails/requests/{request_id}/{file_stem}_thumb.jpg"
    web_key = f"web/requests/{request_id}/{file_stem}_web.jpg"
    client.upload_file(thumb_path, cfg["bucket"], thumb_key, ExtraArgs={"ContentType": "image/jpeg"})
    client.upload_file(web_path, cfg["bucket"], web_key, ExtraArgs={"ContentType": "image/jpeg"})
    return build_public_url(cfg["bucket"], thumb_key), build_public_url(cfg["bucket"], web_key)


@celery.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 5},
)
def process_request_photo(self, photo_id: int) -> None:
    with create_app().app_context():
        photo: Optional[RequestPhoto] = RequestPhoto.query.get(photo_id)
        if not photo:
            return

        try:
            photo.ml_status = PhotoMlStatus.PROCESSING
            db.session.commit()

            request: Request = photo.request or Request.query.get(photo.request_id)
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
                request_id=photo.request_id,
                file_stem=file_stem,
                thumb_path=thumb_path,
                web_path=web_path,
            )
            photo.thumbnail_url = uploaded_thumb_url
            photo.s3_url = uploaded_web_url
            photo.primary_diseases = primary_diseases
            photo.analysis_report = analysis_report
            photo.ml_status = PhotoMlStatus.DONE

            try:
                os.remove(raw_path)
            except OSError:
                pass
            try:
                os.remove(thumb_path)
            except OSError:
                pass
            try:
                os.remove(web_path)
            except OSError:
                pass

            db.session.commit()

        except UnidentifiedImageError:
            photo.ml_status = PhotoMlStatus.FAILED
            photo.analysis_report = "Невозможно распознать изображение (невалидный формат/повреждение)."
            db.session.commit()
            return
        except Exception as e:
            photo.ml_status = PhotoMlStatus.FAILED
            photo.analysis_report = f"Ошибка обработки изображения: {str(e)}"
            db.session.commit()
            raise

