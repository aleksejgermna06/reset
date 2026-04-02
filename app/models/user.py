from app import db
from app.utils.time import utc_now

import bcrypt
from sqlalchemy import Enum as SAEnum
from app.models.enums import UserRole, enum_values
import re
from sqlalchemy.orm import validates

class User(db.Model):
    __tablename__ = 'users'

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

    refresh_token = db.Column(db.String(500), unique=True, nullable=True)


    profile = db.relationship("Profile", back_populates="user", uselist=False)

    @validates('email')
    def validate_email(self, key, email):
        if not email:
            raise ValueError("Email is required")
        if not re.match(r'^\S+@\S+\.\S+$', email) or ' ' in email:
            raise ValueError("Invalid email format")
        return email

    @validates('password_hash')
    def validate_password(self, key, password):
        if not password:
            raise ValueError("Password is required")

        if len(password) < 8:
            raise ValueError("Password must be at least 8 characters long")

        if not any(char.isdigit() for char in password):
            raise ValueError("Password must contain at least one digit")

        if not any(char.isupper() for char in password):
            raise ValueError("Password must contain at least one uppercase letter")

        if not any(char.islower() for char in password):
            raise ValueError("Password must contain at least one lowercase letter")

        if ' ' in password:
            raise ValueError("Password cannot contain spaces")

        return password

    def __repr__(self) -> str:
        return f"<User {self.username} ({self.role})>"

    def set_password(self, password: str) -> None:
        self.validate_password('password_hash', password)

        self.password_hash = bcrypt.hashpw(
            password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.checkpw(password.encode("utf-8"), self.password_hash.encode("utf-8"))

    def set_refresh_token(self, token: str):
        self.refresh_token = token

    def clear_refresh_token(self):
        self.refresh_token = None


class Profile(db.Model):
    __tablename__ = "profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    full_name = db.Column(db.String(255))
    phone = db.Column(db.String(50))
    avatar = db.Column(db.String(500))
    bio = db.Column(db.Text)

    user = db.relationship("User", back_populates="profile")

    def to_dict(self) -> dict:
        return {
            "id": self.user_id,
            "email": self.user.email,
            "username": self.user.username,
            "role": self.user.role,
            "is_verified": self.user.is_verified,
            "full_name": self.full_name,
            "phone": self.phone,
            "avatar": self.avatar,
            "bio": self.bio,
            "created_at": self.user.created_at.isoformat(),
        }

    def __repr__(self) -> str:
        return f"<Profile user_id={self.user_id}>"