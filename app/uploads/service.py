import logging
import os

from app import db
from app.core.error_handlers.error_code import ErrorCode
from app.core.error_handlers.service_error import ServiceError
from app.tasks.image_analysis import process_request_photo
from app.utils.s3_storage import build_public_url_from_s3_url, upload_fileobj_to_s3

logger = logging.getLogger(__name__)


def _guess_content_type(filename: str, fallback: str | None = None) -> str:
    name = (filename or "").lower()
    if name.endswith(".png"):
        return "image/png"
    if name.endswith(".webp"):
        return "image/webp"
    if name.endswith(".gif"):
        return "image/gif"
    if name.endswith((".jpg", ".jpeg")):
        return "image/jpeg"
    return fallback or "image/jpeg"


def schedule_photo_ml_analysis(photo_id: int) -> None:
    """Поставить Celery-задачу анализа; при недоступности брокера — синхронный fallback."""
    try:
        process_request_photo.delay(photo_id)
        logger.info(
            "Celery task process_request_photo queued for photo_id=%s", photo_id
        )
    except Exception as exc:
        logger.warning("Celery delay failed for photo_id=%s: %s", photo_id, exc)
        try:
            process_request_photo.apply_async(args=[photo_id])
            logger.info("Celery apply_async queued for photo_id=%s", photo_id)
        except Exception as exc2:
            logger.error(
                "Celery apply_async failed for photo_id=%s: %s", photo_id, exc2
            )
            try:
                process_request_photo.apply(args=[photo_id])
                logger.info("Celery sync apply finished for photo_id=%s", photo_id)
            except Exception as exc3:
                logger.exception("ML analysis could not run for photo_id=%s", photo_id)


class UploadService:
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

    def _allowed_file(self, filename: str) -> bool:
        return (
            "." in filename
            and filename.rsplit(".", 1)[1].lower() in self.ALLOWED_EXTENSIONS
        )

    def upload_file_for_request(
        self, user_id: int, request_id: int, flask_request
    ) -> dict:
        from app.models.request import Request
        from app.models.request_photo import RequestPhoto
        from app.uploads.enums.photo_ml_status_enum import PhotoMlStatus

        if "file" not in flask_request.files:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR, message="File is required"
            )

        file = flask_request.files["file"]
        filename = (file.filename or "").strip() or "photo.jpg"

        if not self._allowed_file(filename):
            raise ServiceError(
                code=ErrorCode.INVALID_FILE_TYPE,
                message=f"Разрешенные типы: {', '.join(self.ALLOWED_EXTENSIONS)}",
            )

        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)

        if file_size > self.MAX_FILE_SIZE:
            raise ServiceError(
                code=ErrorCode.FILE_TOO_LARGE,
                message=f"Максимальный размер: {self.MAX_FILE_SIZE // (1024 * 1024)} MB",
            )

        request_model = Request.query.get(request_id)
        if not request_model:
            raise ServiceError(code=ErrorCode.REQUEST_NOT_FOUND)

        if request_model.client_id != user_id:
            raise ServiceError(code=ErrorCode.FORBIDDEN)

        existing_photos_count = RequestPhoto.query.filter_by(
            diagnostic_request_id=request_id
        ).count()
        is_main_requested = flask_request.form.get("is_main", "false").lower() == "true"
        is_main = existing_photos_count == 0 or is_main_requested

        if not getattr(file, "content_type", None):
            file.content_type = _guess_content_type(filename)

        try:
            s3_url = upload_fileobj_to_s3(
                file_obj=file, user_id=user_id, filename=filename
            )
        except Exception as e:
            raise ServiceError(
                code=ErrorCode.UPLOAD_FAILED,
                message=f"Ошибка загрузки в хранилище: {str(e)}",
            )

        photo = RequestPhoto(
            diagnostic_request_id=request_id,
            s3_url=s3_url,
            ml_status=PhotoMlStatus.PENDING,
            is_main=is_main,
        )
        db.session.add(photo)
        db.session.commit()

        if is_main:
            RequestPhoto.query.filter(
                RequestPhoto.diagnostic_request_id == request_id,
                RequestPhoto.id != photo.id,
            ).update({"is_main": False})
            db.session.commit()

        schedule_photo_ml_analysis(photo.id)

        result = photo.to_dict()
        result["public_url"] = build_public_url_from_s3_url(photo.s3_url)
        result["is_main"] = photo.is_main
        return result

    def set_main_photo(self, photo_id: int, user_id: int, request_id: int) -> dict:
        from app.models.request import Request
        from app.models.request_photo import RequestPhoto

        request = Request.query.get(request_id)
        if not request or request.client_id != user_id:
            raise ServiceError(code=ErrorCode.FORBIDDEN)

        photo = RequestPhoto.query.filter_by(
            id=photo_id, diagnostic_request_id=request_id
        ).first()

        if not photo:
            raise ServiceError(code=ErrorCode.FILE_NOT_FOUND)

        RequestPhoto.query.filter_by(diagnostic_request_id=request_id).update(
            {"is_main": False}
        )

        photo.is_main = True
        db.session.commit()

        result = photo.to_dict()
        result["public_url"] = build_public_url_from_s3_url(photo.s3_url)
        return result

    def delete_photo(self, photo_id: int, user_id: int, request_id: int) -> dict:
        from app.models.request import Request
        from app.models.request_photo import RequestPhoto
        from app.utils.s3_storage import delete_file_from_s3

        request = Request.query.get(request_id)
        if not request or request.client_id != user_id:
            raise ServiceError(code=ErrorCode.FORBIDDEN)

        photo = RequestPhoto.query.filter_by(
            id=photo_id, diagnostic_request_id=request_id
        ).first()

        if not photo:
            raise ServiceError(code=ErrorCode.FILE_NOT_FOUND)

        from app.utils.s3_storage import parse_s3_url

        bucket, key = parse_s3_url(photo.s3_url)
        if key:
            delete_file_from_s3(key)

        db.session.delete(photo)
        db.session.commit()

        return {"message": "Photo deleted successfully"}

    def get_photo_url(self, photo_id: int, user_id: int, request_id: int) -> dict:
        """Получение публичной ссылки на фото"""
        from app.models.request import Request
        from app.models.request_photo import RequestPhoto
        from app.utils.s3_storage import (
            build_public_url_from_s3_url,
            generate_presigned_get,
        )

        request = Request.query.get(request_id)
        if not request:
            raise ServiceError(
                code=ErrorCode.REQUEST_NOT_FOUND, message="Заявка не найдена"
            )

        if request.client_id != user_id:
            raise ServiceError(
                code=ErrorCode.FORBIDDEN, message="Нет доступа к этой заявке"
            )

        photo = RequestPhoto.query.filter_by(
            id=photo_id, diagnostic_request_id=request_id
        ).first()

        if not photo:
            raise ServiceError(code=ErrorCode.FILE_NOT_FOUND, message="Фото не найдено")

        public_url = build_public_url_from_s3_url(photo.s3_url)

        if not public_url or public_url.startswith("/test_data/"):
            from app.utils.s3_storage import parse_s3_url

            bucket, key = parse_s3_url(photo.s3_url)
            if key:
                presigned_url = generate_presigned_get(key, expires_in=3600)
                return {
                    "photo_id": photo.id,
                    "url": presigned_url,
                    "is_main": photo.is_main,
                    "expires_in": 3600,
                }

        return {"photo_id": photo.id, "url": public_url, "is_main": photo.is_main}
