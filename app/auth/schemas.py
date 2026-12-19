import re

from flask_restx import Namespace, fields
from pydantic import BaseModel, Field, field_validator

auth_ns = Namespace("auth", description="Аутентификация и профиль")


register_model = auth_ns.model(
    "Register",
    {
        "email": fields.String(required=True),
        "username": fields.String(required=True),
        "password": fields.String(required=True),
        "role": fields.String(required=False, description="client|expert|admin"),
        "ref": fields.String(description="Реферальный код", required=False),
    },
)

login_model = auth_ns.model(
    "Login",
    {
        "login": fields.String(required=True, description="email или username"),
        "password": fields.String(required=True),
    },
)

token_response_model = auth_ns.model(
    "TokenResponse",
    {
        "access_token": fields.String(required=True),
        "refresh_token": fields.String(required=True),
        "token_type": fields.String(required=True),
        "access_expires_in": fields.Integer(required=True),
        "refresh_expires_in": fields.Integer(required=True),
        "user": fields.Raw(required=True),
    },
)

user_model = auth_ns.model(
    "User",
    {
        "id": fields.Integer(required=True),
        "email": fields.String(required=True),
        "username": fields.String(required=True),
        "role": fields.String(required=True),
    },
)


change_password_model = auth_ns.model(
    "ChangePassword",
    {
        "current_password": fields.String(required=True),
        "new_password": fields.String(required=True),
    },
)


class ChangePasswordBody(BaseModel):
    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=6)

    @field_validator("new_password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        pattern = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{6,}$"
        if not re.match(pattern, v):
            raise ValueError(
                "Password must be at least 6 characters, include upper/lower case and a digit."
            )
        return v
