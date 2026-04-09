from typing import Any, Dict

from app.core.error_handlers.error_code import ErrorCode
from app.expert.service import ExpertService
from app.profiles.model import ProfileUpdateBody, UserFullResponse
from app.auth.repository import UserRepository
from injector import inject
from app.core.error_handlers.service_error import ServiceError

class UserProfile:
    @inject
    def __init__(self, users: UserRepository):
        self._users = users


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
        from app.models.enums import UserRole

        user = self._users.find_by_id(user_id)
        if not user:
            raise ServiceError(code=ErrorCode.USER_NOT_FOUND)

        payload = UserFullResponse.model_validate(user).model_dump()
        if user.role == UserRole.EXPERT:
            stats = ExpertService.get_expert_stats(user)
            if stats is not None:
                payload["expert_stats"] = stats
        return payload

