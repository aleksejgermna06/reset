from flask import request
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restx import Resource
from injector import inject
from werkzeug.datastructures import FileStorage

from app.profiles.schemas import profile_update_model, profiles_ns, verify_code_model
from app.profiles.service import UserProfile

avatar_upload_parser = profiles_ns.parser()
avatar_upload_parser.add_argument(
    "avatar", location="files", type=FileStorage, required=True
)


def get_current_user_id():
    return int(get_jwt_identity())


@profiles_ns.route("/me")
class UserProfileMe(Resource):
    @inject
    def __init__(self, auth_service: UserProfile, *args, **kwargs):
        self._auth = auth_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @profiles_ns.response(200, "Информация о пользователе")
    def get(self):
        return self._auth.get_me_payload(get_current_user_id()), 200

    @jwt_required()
    @profiles_ns.expect(profile_update_model)
    @profiles_ns.response(200, "Профиль обновлен")
    def put(self):
        profile = self._auth.update_user_profile(
            user_id=get_current_user_id(),
            data=request.get_json() or {},
        )
        return profile.model_dump(), 200


@profiles_ns.route("/verify/send")
class VerificationSend(Resource):
    @inject
    def __init__(self, profile_service: UserProfile, **kwargs):
        self._profile_service = profile_service
        super().__init__(**kwargs)

    @jwt_required()
    @profiles_ns.response(200, "Код подтверждения отправлен")
    @profiles_ns.response(401, "Требуется авторизация")
    def post(self):
        result = self._profile_service.send_verification_email(
            user_id=get_current_user_id()
        )
        return result, 200


@profiles_ns.route("/verify")
class VerificationConfirm(Resource):
    @inject
    def __init__(self, profile_service: UserProfile, **kwargs):
        self._profile_service = profile_service
        super().__init__(**kwargs)

    @jwt_required()
    @profiles_ns.expect(verify_code_model)
    @profiles_ns.response(200, "Email подтвержден")
    @profiles_ns.response(400, "Неверный код")
    @profiles_ns.response(401, "Требуется авторизация")
    def post(self):
        data = request.get_json() or {}
        code = data.get("code")

        result = self._profile_service.verify_email(
            user_id=get_current_user_id(), code=code
        )
        return result, 200


@profiles_ns.route("/me/avatar")
class UserAvatar(Resource):
    @inject
    def __init__(self, auth_service: UserProfile, *args, **kwargs):
        self._auth = auth_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @profiles_ns.expect(avatar_upload_parser)
    @profiles_ns.response(200, "Аватар загружен")
    @profiles_ns.response(400, "Ошибка валидации")
    def post(self):
        user_id = get_current_user_id()
        result = self._auth.upload_avatar(user_id, request)
        return result, 200

    @jwt_required()
    @profiles_ns.response(200, "Аватар удален")
    def delete(self):
        user_id = get_current_user_id()
        result = self._auth.delete_avatar(user_id)
        return result, 200
