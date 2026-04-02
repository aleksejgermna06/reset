from flask_restx import Namespace, fields

from app.models.enums import UserRole

auth_ns = Namespace("auth", description="Аутентификация и управление пользователями")

register_model = auth_ns.model(
    "Register",
    {
        "email": fields.String(required=True, description="Email пользователя"),
        "username": fields.String(required=True, description="Имя пользователя"),
        "password": fields.String(required=True, description="Пароль"),
        "role": fields.String(
            description="Роль",
            enum=[e.value for e in UserRole],
            default=UserRole.CLIENT.value,
        ),
    },
)

login_model = auth_ns.model(
    "Login",
    {
        "login": fields.String(required=True, description="Email или имя пользователя"),
        "password": fields.String(required=True, description="Пароль"),
    },
)

refresh_model = auth_ns.model(
    "Refresh",
    {"refresh_token": fields.String(required=True, description="Refresh токен")},
)

profile_update_model = auth_ns.model(
    "ProfileUpdate",
    {
        "full_name": fields.String(description="Полное имя"),
        "phone": fields.String(description="Телефон"),
        "avatar": fields.String(description="URL аватара"),
        "bio": fields.String(description="О себе"),
    },
)

user_model = auth_ns.model(
    "User",
    {
        "id": fields.Integer,
        "email": fields.String,
        "username": fields.String,
        "role": fields.String,
        "is_verified": fields.Boolean,
        "created_at": fields.String,
    },
)

token_response_model = auth_ns.model(
    "TokenResponse",
    {
        "access_token": fields.String,
        "refresh_token": fields.String,
        "token_type": fields.String,
        "access_expires_in": fields.Integer,
        "refresh_expires_in": fields.Integer,
        "user": fields.Nested(user_model),
    },
)
