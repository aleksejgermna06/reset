from typing import Any, Dict

from app.core.error_handlers.error_code import ErrorCode
from app.expert.service import ExpertService
from app.profiles.model import ProfileUpdateBody, UserFullResponse
from app.auth.user_repository import UserRepository
from injector import inject
from app.core.error_handlers.service_error import ServiceError
from app.tasks.mail_push_sms import EmailService


class UserProfile:
    @inject
    def __init__(self, users: UserRepository, expert_service: ExpertService):
        self._users = users
        self._expert_service = expert_service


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

        code = "108074"#сделал пока так, чтобы не сохранять в бд(вообще можно сделать таблицу, и хранить их условно по 15 минут)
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

