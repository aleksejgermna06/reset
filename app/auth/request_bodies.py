import re
from typing import Any, Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)

from app.auth.enums.user_role_enum import UserRole
from app.models.user import User


class RegisterBody(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=8)
    role: str = "client"
    ref: Optional[str] = None

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        pattern = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$"
        if not re.match(pattern, v):
            raise ValueError(
                "Password must be at least 8 characters, include upper/lower case and a digit."
            )
        return v

    @classmethod
    def from_request(cls, req):
        return cls.model_validate(req.get_json() or {})


class LoginBody(BaseModel):
    login: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class ProfileBody(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    avatar: Optional[str] = None
    bio: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

    @field_validator("*", mode="before")
    @classmethod
    def strip_strings(cls, v: Any) -> Any:
        if v is None:
            return None
        if isinstance(v, str):
            return v.strip() or None
        return v


class RefreshBody(BaseModel):
    refresh_token: str = Field(..., min_length=1)


class UserFullResponse(BaseModel):
    id: int
    email: EmailStr
    username: str
    role: UserRole
    is_verified: bool
    profile: Optional[ProfileBody] = None

    model_config = ConfigDict(from_attributes=True)

    @model_validator(mode="before")
    @classmethod
    def nest_profile(cls, data: Any) -> Any:
        if isinstance(data, User):
            return {
                "id": data.id,
                "email": data.email,
                "username": data.username,
                "role": data.role,
                "is_verified": data.is_verified,
                "profile": {
                    "full_name": data.full_name,
                    "phone": data.phone,
                    "avatar": data.avatar,
                    "bio": data.bio,
                },
            }
        return data
