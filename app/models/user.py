from typing import Any, Dict

import bcrypt
from sqlalchemy import Enum as SAEnum

from app import db
from app.auth.enums.user_role_enum import UserRole
from app.expert_moderation.enums.enums import enum_values
from app.utils.time import utc_now


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username = db.Column(db.String(100), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(
        SAEnum(UserRole, name="user_role_enum", values_callable=enum_values),
        nullable=False,
        default=UserRole.CLIENT,
    )
    is_verified = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now)
    webhook_url = db.Column(db.String(500), nullable=True)
    refresh_token = db.Column(db.String(500), nullable=True)

    full_name = db.Column(db.String(255), nullable=True)
    phone = db.Column(db.String(50), nullable=True)
    avatar = db.Column(db.String(500), nullable=True)
    bio = db.Column(db.Text, nullable=True)
    language = db.Column(
        db.String(5), nullable=False, default="ru", server_default="ru"
    )

    # Moderation / messaging restrictions
    is_blocked = db.Column(db.Boolean, default=False, nullable=False)
    block_reason = db.Column(db.String(500), nullable=True)
    blocked_at = db.Column(db.DateTime, nullable=True)

    is_muted = db.Column(db.Boolean, default=False, nullable=False)
    muted_until = db.Column(db.DateTime, nullable=True)

    requests = db.relationship("Request", back_populates="client", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<User {self.username} ({self.role})>"

    def set_password(self, password: str) -> None:
        self.password_hash = bcrypt.hashpw(
            password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.checkpw(
            password.encode("utf-8"), self.password_hash.encode("utf-8")
        )

    def set_refresh_token(self, token: str):
        self.refresh_token = token

    def clear_refresh_token(self):
        self.refresh_token = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "role": self.role.value if hasattr(self.role, "value") else self.role,
            "is_verified": self.is_verified,
            "is_blocked": self.is_blocked,
            "is_muted": self.is_muted,
            "profile": {
                "full_name": self.full_name,
                "phone": self.phone,
                "avatar": self.avatar,
                "bio": self.bio,
            },
            "language": self.language or "ru",
        }
