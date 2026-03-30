from app import db
from datetime import datetime
from app.utils.time import utc_now

import bcrypt


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username = db.Column(db.String(100), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)  # убрать
    role = db.Column(
        db.Enum("client", "expert", "admin", name="user_role_enum"),
        nullable=False,
        default="client",
    )
    is_verified = db.Column(db.Boolean, default=False, nullable=False)
    avg_rating = db.Column(db.Float, default=0.0)  # убрать
    created_at = db.Column(db.DateTime, default=utc_now)

    profile = db.relationship("Profile", back_populates="user", uselist=False)

    def __repr__(self) -> str:
        return f"<User {self.username} ({self.role})>"

    def set_password(self, password: str) -> None: #временно
        self.password_hash = bcrypt.hashpw(
            password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.checkpw(password.encode("utf-8"), self.password_hash.encode("utf-8"))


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
            "avg_rating": self.user.avg_rating,
            "full_name": self.full_name,
            "phone": self.phone,
            "avatar": self.avatar,
            "bio": self.bio,
            "created_at": self.user.created_at.isoformat(),
        }

    def __repr__(self) -> str:
        return f"<Profile user_id={self.user_id}>"