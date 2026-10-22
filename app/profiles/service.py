import os
from typing import Any, Dict

from injector import inject
from werkzeug.utils import secure_filename

from app import db
from app.auth.user_repository import UserRepository
from app.core.error_handlers.error_code import ErrorCode
from app.core.error_handlers.service_error import ServiceError
from app.expert.service import ExpertService
from app.models.user import User
from app.profiles.model import ProfileUpdateBody, UserFullResponse
from app.tasks.mail_push_sms import EmailService
from app.utils.s3_storage import (
    build_public_url_from_s3_url,
    delete_file_from_s3,
    upload_fileobj_to_s3,
)


class UserProfile:
    @inject
    def __init__(self, users: UserRepository, expert_service: ExpertService):
        self._users = users
        self._expert_service = expert_service

    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
    MAX_FILE_SIZE = 5 * 1024 * 1024

    def update_user_profile(self, user_id: int, data: dict) -> ProfileUpdateBody:
        user = self._users.find_by_id(user_id)
        if not user:
            raise ServiceError(code=ErrorCode.USER_NOT_FOUND)

        allowed_fields = ["full_name", "phone", "avatar", "bio"]
        for field in allowed_fields:
            if field in data:
                setattr(user, field, data[field])

        self._users.commit()
        return ProfileUpdateBody.model_validate(user)

    @staticmethod
    def get_public_url(s3_url: str) -> str:
        if not s3_url:
            return "/static/placeholder.png"

        if s3_url.startswith("http"):
            return s3_url

        if s3_url.startswith("s3://"):
            from flask import current_app

            path = (
                s3_url.replace("s3://", "").split("/", 1)[1]
                if "/" in s3_url[5:]
                else ""
            )
            s3_endpoint = current_app.config.get(
                "S3_ENDPOINT_URL", "http://localhost:9000"
            )
            return f"{s3_endpoint}/{path}"

        return "/static/placeholder.png"

    def get_me_payload(self, user_id: int) -> Dict[str, Any]:
        from app.auth.enums.user_role_enum import UserRole

        user = self._users.find_by_id(user_id)
        if not user:
            raise ServiceError(code=ErrorCode.USER_NOT_FOUND)

        payload = UserFullResponse.model_validate(user).model_dump()
        if user.role == UserRole.EXPERT:
            stats = self._expert_service.get_expert_stats(user.id)
            if stats is not None:
                payload["expert_stats"] = stats
        return payload

    def send_verification_email(self, user_id: int) -> dict:
        user = self._users.find_by_id(user_id)
        if not user:
            raise ServiceError(code=ErrorCode.USER_NOT_FOUND)

        if user.is_verified:
            raise ServiceError(code=ErrorCode.ALREADY_VERIFIED)

        code = "108074"  # сделал пока так, чтобы не сохранять в бд(вообще можно сделать таблицу, и хранить их условно по 15 минут)
        self._users.commit()

        EmailService.send_verification_code(user.email, code)

        return {"message": "Code sent to email", "expires_in": 15}

    def verify_email(self, user_id: int, code: str) -> dict:
        user = self._users.find_by_id(user_id)
        if not user:
            raise ServiceError(code=ErrorCode.USER_NOT_FOUND)

        if user.is_verified:
            raise ServiceError(code=ErrorCode.ALREADY_VERIFIED)

        if code != "108074":
            raise ServiceError(code=ErrorCode.INVALID_VERIFICATION_CODE)

        user.is_verified = True

        self._users.commit()

        return {"message": "Email verified", "is_verified": True}

    def _allowed_file(self, filename: str) -> bool:
        return (
            "." in filename
            and filename.rsplit(".", 1)[1].lower() in self.ALLOWED_EXTENSIONS
        )

    def upload_avatar(self, user_id: int, flask_request) -> dict:
        """Загрузить аватар пользователя в S3"""

        if "avatar" not in flask_request.files:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR, message="File is required"
            )

        file = flask_request.files["avatar"]

        if file.filename == "":
            raise ServiceError(code=ErrorCode.FILENAME_REQUIRED)

        if not self._allowed_file(file.filename):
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

        user = self._users.find_by_id(user_id)
        if not user:
            raise ServiceError(code=ErrorCode.USER_NOT_FOUND)

        try:
            s3_url = upload_fileobj_to_s3(
                file_obj=file, user_id=user_id, filename=file.filename, prefix="avatar"
            )
        except Exception as e:
            raise ServiceError(
                code=ErrorCode.UPLOAD_FAILED,
                message=f"Ошибка загрузки в хранилище: {str(e)}",
            )

        if user.avatar:
            self._delete_from_s3(user.avatar)

        public_url = build_public_url_from_s3_url(s3_url)

        user.avatar = public_url
        db.session.commit()

        return {"message": "Аватар успешно загружен", "avatar_url": public_url}

    def delete_avatar(self, user_id: int) -> dict:
        user = self._users.find_by_id(user_id)
        if not user:
            raise ServiceError(code=ErrorCode.USER_NOT_FOUND)

        if user.avatar:
            self._delete_from_s3(user.avatar)
            user.avatar = None
            db.session.commit()

        return {"message": "Аватар удален"}

    def _delete_from_s3(self, s3_url: str):
        from app.utils.s3_storage import delete_file_from_s3

        try:
            delete_file_from_s3(s3_url)
        except Exception as e:
            print(f"Error deleting from S3: {e}")
