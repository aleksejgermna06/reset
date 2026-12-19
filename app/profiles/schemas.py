from flask_restx import Namespace, fields

profiles_ns = Namespace("profiles", description="Аутентификация и профиль")


profile_update_model = profiles_ns.model(
    "ProfileUpdate",
    {
        "full_name": fields.String(required=False),
        "phone": fields.String(required=False),
        "avatar": fields.String(required=False),
        "bio": fields.String(required=False),
    },
)

verify_code_model = profiles_ns.model(
    "VerifyCode",
    {
        "code": fields.String(
            required=True,
            min_length=8,
            max_length=8,
            description="8-значный код верификации",
        )
    },
)
