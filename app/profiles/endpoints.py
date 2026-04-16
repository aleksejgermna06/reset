from flask import request
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restx import Resource
from injector import inject

from app.profiles.service import UserProfile
from app.profiles.schemas import (
    profile_update_model,
    profiles_ns,
    verify_code_model,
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
@profiles_ns.route("/verify")
class VerificationHandler(Resource):
    @inject
    def __init__(self, auth_service: UserProfile, **kwargs):
        self._auth = auth_service
        super().__init__(**kwargs)

    def post(self):
        path = request.path

        if path.endswith('/verify/send'):
            return self._send_verification()

        elif path.endswith('/verify'):
            return self._verify_email()

        return {"message": "Endpoint not found"}, 404

    @jwt_required()
    def _send_verification(self):
        result = self._auth.send_verification_email(
            user_id=get_current_user_id()
        )
        return result, 200

    @profiles_ns.expect(verify_code_model)
    @jwt_required()
    def _verify_email(self):
        data = request.get_json() or {}
        code = data.get('code')

        result = self._auth.verify_email(
            user_id=get_current_user_id(),
            code=code
        )
        return result, 200
