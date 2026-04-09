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



