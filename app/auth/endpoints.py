from flask import request
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restx import Resource
from injector import inject

from app.auth.model import RegisterBody
from app.auth.service import UserService
from app.auth.schemas import (
    register_model,
    login_model,
    profile_update_model,
    token_response_model,
    user_model,
    auth_ns,
    refresh_ns,
)


def get_current_user_id():
    return int(get_jwt_identity())


@auth_ns.route("/register")
class Register(Resource):
    @inject
    def __init__(self, auth_service: UserService, *args, **kwargs):
        self._auth = auth_service
        super().__init__(*args, **kwargs)

    @auth_ns.expect(register_model)
    @auth_ns.response(201, "Пользователь создан", user_model)
    def post(self):
        body = RegisterBody.from_request(request)

        _, payload = self._auth.register(
            email=body.email,
            username=body.username,
            password=body.password,
            role_str=body.role,
        )

        return {"message": "User created successfully", "user": payload}, 201


@auth_ns.route("/login")
class Login(Resource):
    @inject
    def __init__(self, auth_service: UserService, *args, **kwargs):
        self._auth = auth_service
        super().__init__(*args, **kwargs)

    @auth_ns.expect(login_model)
    @auth_ns.response(200, "Успешный вход", token_response_model)
    def post(self):
        data = request.get_json() or {}

        result = self._auth.authenticate_user(
            login=data.get("login"),
            password=data.get("password"),
        )

        return result, 200


@auth_ns.route("/logout")
class Logout(Resource):
    @inject
    def __init__(self, auth_service: UserService, *args, **kwargs):
        self._auth = auth_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @auth_ns.response(200, "Успешный выход")
    def post(self):
        self._auth.logout_user(get_current_user_id())
        return {"message": "Successfully logged out"}, 200


@auth_ns.route("/me")
class CurrentUser(Resource):
    @inject
    def __init__(self, auth_service: UserService, *args, **kwargs):
        self._auth = auth_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @auth_ns.response(200, "Информация о пользователе")
    def get(self):
        return self._auth.get_me_payload(get_current_user_id()), 200


@auth_ns.route("/profile")
class UpdateProfile(Resource):
    @inject
    def __init__(self, auth_service: UserService, *args, **kwargs):
        self._auth = auth_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @auth_ns.expect(profile_update_model)
    @auth_ns.response(200, "Профиль обновлен")
    def put(self):
        profile = self._auth.update_user_profile(
            user_id=get_current_user_id(),
            data=request.get_json() or {},
        )
        return profile.model_dump(), 200


@refresh_ns.route("")
class RefreshToken(Resource):
    @inject
    def __init__(self, user_service: UserService, *args, **kwargs):
        self._service = user_service
        super().__init__(*args, **kwargs)

    @refresh_ns.doc(security="Bearer Auth")
    @jwt_required(refresh=True)
    @refresh_ns.response(200, "Токен обновлен")
    def post(self):
        result = self._service.refresh_user_tokens(get_current_user_id())
        return result, 200