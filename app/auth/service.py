from typing import Any, Dict, Tuple

from injector import inject

from app.auth.request_bodies import UserFullResponse
from app.auth.user_repository import UserRepository
from app.core.error_handlers.error_code import ErrorCode
from app.core.error_handlers.service_error import ServiceError
from app.core.security import generate_user_tokens
from app.models.user import User


class UserService:
    @inject
    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository

    def register(
        self,
        email: str,
        username: str,
        password: str,
        role_str: str,
        referral_code: str = None,
        ip_address: str = None,
        user_agent: str = None,
    ) -> Tuple[User, Dict[str, Any]]:
        from app.auth.enums.user_role_enum import UserRole
        from app.referral_systems.service import ReferralService

        try:
            role = UserRole(role_str)
        except ValueError:
            raise ServiceError(code=ErrorCode.INVALID_ROLE)

        if role != UserRole.CLIENT:
            raise ServiceError(code=ErrorCode.INVALID_ROLE)

        if self._user_repository.find_by_email(email):
            raise ServiceError(code=ErrorCode.EMAIL_EXISTS)

        if self._user_repository.find_by_username(username):
            raise ServiceError(code=ErrorCode.USERNAME_EXISTS)

        try:
            user = User(email=email, username=username, role=role)
            user.set_password(password)
            self._user_repository.add(user)
            self._user_repository.commit()
        except Exception:
            self._user_repository.rollback()
            raise

        referral_service = ReferralService()
        referral_service.get_or_create_profile(
            user_id=user.id,
            referrer_code=referral_code,
            ip_address=ip_address,
            user_agent=user_agent,
        )

        if referral_code:
            from app.referral_systems.repository import ReferralRepository

            repo = ReferralRepository()
            referrer_profile = repo.get_profile_by_code(referral_code)
            if referrer_profile:
                referral_service.earn_bonus(
                    user_id=referrer_profile.user_id,
                    amount=100,
                    description=f"Бонус за регистрацию пользователя {username}",
                    reference_id=user.id,
                )
            repo.mark_conversion(referral_code, user.id)

        return user, User.to_dict(user)

    def authenticate_user(self, login, password):
        user = self._user_repository.find_by_login(login)

        if not user or not user.check_password(password):
            raise ServiceError(code=ErrorCode.INVALID_CREDENTIALS)

        if user.is_blocked:
            raise ServiceError(code=ErrorCode.USER_BLOCKED)

        tokens = generate_user_tokens(user)
        user.set_refresh_token(tokens["refresh_token"])
        self._user_repository.commit()

        from flask import session

        from app.translation.service import normalize_locale

        if getattr(user, "language", None):
            session["lang"] = normalize_locale(user.language)

        return {
            **tokens,
            "user": User.to_dict(user),
        }

    def logout_user(self, user_id: int):
        user = self._user_repository.find_by_id(user_id)
        if user:
            user.clear_refresh_token()
            self._user_repository.commit()
        return True

    def refresh_user_tokens(self, user_id: int):
        user = self._user_repository.find_by_id(user_id)
        if not user:
            raise ServiceError(code=ErrorCode.USER_NOT_FOUND)

        if user.is_blocked:
            raise ServiceError(code=ErrorCode.USER_BLOCKED)

        tokens = generate_user_tokens(user)
        user.set_refresh_token(tokens["refresh_token"])
        self._user_repository.commit()

        return tokens

    def change_password(
        self, user_id: int, current_password: str, new_password: str
    ) -> dict:
        user = self._user_repository.find_by_id(user_id)
        if not user:
            raise ServiceError(code=ErrorCode.USER_NOT_FOUND)

        if not user.check_password(current_password):
            raise ServiceError(code=ErrorCode.INVALID_CREDENTIALS)

        user.set_password(new_password)
        self._user_repository.commit()

        return {"message": "Password changed successfully"}
