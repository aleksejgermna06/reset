from typing import Any, Dict, Tuple

from app.core.error_handlers.error_code import ErrorCode
from app.core.security import generate_user_tokens
from app.auth.model import UserFullResponse
from app.auth.repository import UserRepository
from app.models.user import User
from injector import inject
from app.core.error_handlers.service_error import ServiceError

class UserService:
    @inject
    def __init__(self, users: UserRepository):
        self._users = users

    def register(
        self,
        email: str,
        username: str,
        password: str,
        role_str: str,
    ) -> Tuple[User, Dict[str, Any]]:
        from app.models.enums import UserRole

        try:
            role = UserRole(role_str)
        except ValueError:
            raise ServiceError(code=ErrorCode.INVALID_ROLE)

        if self._users.find_by_email(email):
            raise ServiceError(code=ErrorCode.EMAIL_EXISTS)

        if self._users.find_by_username(username):
            raise ServiceError(code=ErrorCode.USERNAME_EXISTS)

        try:
            user = User(email=email, username=username, role=role)
            user.set_password(password)
            self._users.add(user)
            self._users.commit()
        except Exception:
            self._users.rollback()
            raise

        return user, UserFullResponse.model_validate(user).model_dump()

    def authenticate_user(self, login, password):
        if not login or not password:
            raise ServiceError(code=ErrorCode.LOGIN_PASSWORD_REQUIRED)

        user = self._users.find_by_login(login)

        if not user or not user.check_password(password):
            raise ServiceError(code=ErrorCode.INVALID_CREDENTIALS)

        tokens = generate_user_tokens(user)
        user.set_refresh_token(tokens["refresh_token"])
        self._users.commit()

        return {
            **tokens,
            "user": UserFullResponse.model_validate(user).model_dump(),
        }

    def logout_user(self, user_id: int):
        user = self._users.find_by_id(user_id)
        if user:
            user.clear_refresh_token()
            self._users.commit()
        return True

    def refresh_user_tokens(self, user_id: int):
        user = self._users.find_by_id(user_id)
        if not user:
            raise ServiceError(code=ErrorCode.USER_NOT_FOUND)

        tokens = generate_user_tokens(user)
        user.set_refresh_token(tokens["refresh_token"])
        self._users.commit()

        return tokens

    def change_password(self, user_id: int, current_password: str, new_password: str) -> dict:
        user = self._users.find_by_id(user_id)
        if not user:
            raise ServiceError(code=ErrorCode.USER_NOT_FOUND)

        if not user.check_password(current_password):
            raise ServiceError(code=ErrorCode.INVALID_CREDENTIALS)

        if len(new_password) < 6:
            raise ServiceError(code=ErrorCode.VALIDATION_ERROR, message="Password must be at least 6 characters")

        user.set_password(new_password)
        self._users.commit()

        return {"message": "Password changed successfully"}