from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, field_validator, model_validator

from app.auth.enums.user_role_enum import UserRole
from app.models.user import User



class ProfileUpdateBody(BaseModel):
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


class UserFullResponse(BaseModel):
    id: int
    email: EmailStr
    username: str
    role: UserRole
    is_verified: bool
    profile: Optional[ProfileUpdateBody] = None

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

