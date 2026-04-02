from typing import Any, Dict, Optional, Tuple

from app.models.enums import UserRole
from app.models.user import Profile, User
from app.repositories.user_repository import UserRepository


class UserService:

    def __init__(self, users: Optional[UserRepository] = None):
        self._users = users or UserRepository()

    def register(
        self,
        email: str,
        username: str,
        password: str,
        role: UserRole = UserRole.CLIENT,
    ) -> Tuple[User, Dict[str, Any]]:
        if self._users.find_by_email(email):
            raise ValueError("EMAIL_EXISTS")

        if self._users.find_by_username(username):
            raise ValueError("USERNAME_EXISTS")

        try:
            user = User(email=email, username=username, role=role)
            user.set_password(password)
            self._users.add(user)
            self._users.flush()
            profile = Profile(user_id=user.id)
            self._users.add_profile(profile)
            self._users.commit()
        except ValueError:
            self._users.rollback()
            raise

        payload = {
            "id": user.id,
            "email": user.email,
            "username": user.username,
            "role": user.role.value if isinstance(user.role, UserRole) else user.role,
            "is_verified": user.is_verified,
            "created_at": user.created_at.isoformat(),
        }
        return user, payload
