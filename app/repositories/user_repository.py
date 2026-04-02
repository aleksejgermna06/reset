from typing import Optional

from sqlalchemy.orm import Session

from app import db
from app.models.user import Profile, User


class UserRepository:

    def __init__(self, session: Optional[Session] = None):
        self._session = session or db.session

    def find_by_id(self, user_id: int) -> Optional[User]:
        return self._session.get(User, user_id)

    def find_by_email(self, email: str) -> Optional[User]:
        return self._session.query(User).filter_by(email=email).first()

    def find_by_username(self, username: str) -> Optional[User]:
        return self._session.query(User).filter_by(username=username).first()

    def find_by_login(self, login: str) -> Optional[User]:
        return self._session.query(User).filter(
            (User.email == login) | (User.username == login)
        ).first()

    def find_by_refresh_token(self, token: str) -> Optional[User]:
        return self._session.query(User).filter_by(refresh_token=token).first()

    def add(self, user: User) -> None:
        self._session.add(user)

    def add_profile(self, profile: Profile) -> None:
        self._session.add(profile)

    def flush(self) -> None:
        self._session.flush()

    def commit(self) -> None:
        self._session.commit()

    def rollback(self) -> None:
        self._session.rollback()
