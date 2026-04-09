from flask_restx import Namespace, fields

auth_ns = Namespace("auth", description="Аутентификация и профиль")
refresh_ns = Namespace("refresh", description="Обновление токена")


register_model = auth_ns.model(
    "Register",
    {
        "email": fields.String(required=True),
        "username": fields.String(required=True),
        "password": fields.String(required=True),
        "role": fields.String(required=False, description="client|expert|admin"),
    },
)

login_model = auth_ns.model(
    "Login",
    {
        "login": fields.String(required=True, description="email или username"),
        "password": fields.String(required=True),
    },
)

profile_update_model = auth_ns.model(
    "ProfileUpdate",
    {
        "full_name": fields.String(required=False),
        "phone": fields.String(required=False),
        "avatar": fields.String(required=False),
        "bio": fields.String(required=False),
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


