from flask import request
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restx import Resource
from injector import inject

from app.auth.request_bodies import RegisterBody
from app.auth.schemas import (
    ChangePasswordBody,
    auth_ns,
    change_password_model,
    login_model,
    register_model,
    token_response_model,
    user_model,
)
from app.auth.service import UserService
from app.tasks.mail_push_sms import EmailService


def get_current_user_id():
    return int(get_jwt_identity())


@auth_ns.route("/register")
class RegisterHandler(Resource):
    @inject
    def __init__(self, auth_service: UserService, *args, **kwargs):
        self.auth_service = auth_service
        super().__init__(*args, **kwargs)

    @auth_ns.expect(register_model)
    @auth_ns.response(201, "Пользователь создан", user_model)
    @auth_ns.response(400, "Ошибка валидации")
    @auth_ns.response(409, "Пользователь уже существует")
    def post(self):
        body = RegisterBody.from_request(request)
        ip_address = request.remote_addr
        user_agent = request.headers.get("User-Agent")
        _, payload = self.auth_service.register(
            email=body.email,
            username=body.username,
            password=body.password,
            role_str=body.role,
            referral_code=body.ref,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        EmailService.send_welcome_email(user_email=body.email, username=body.username)
        return {"message": "User created successfully", "user": payload}, 201


@auth_ns.route("/login")
class LoginHandler(Resource):
    @inject
    def __init__(self, auth_service: UserService, *args, **kwargs):
        self.auth_service = auth_service
        super().__init__(*args, **kwargs)

    @auth_ns.expect(login_model)
    @auth_ns.response(200, "Успешный вход", token_response_model)
    @auth_ns.response(401, "Неверные учетные данные")
    def post(self):
        data = request.get_json() or {}
        result = self.auth_service.authenticate_user(
            login=data.get("login"),
            password=data.get("password"),
        )
        return result, 200


@auth_ns.route("/logout")
class LogoutHandler(Resource):
    @inject
    def __init__(self, auth_service: UserService, *args, **kwargs):
        self.auth_service = auth_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @auth_ns.response(200, "Успешный выход")
    @auth_ns.response(401, "Требуется авторизация")
    def post(self):
        self.auth_service.logout_user(get_current_user_id())
        return {"message": "Successfully logged out"}, 200


@auth_ns.route("/refresh")
class RefreshHandler(Resource):
    @inject
    def __init__(self, user_service: UserService, *args, **kwargs):
        self.user_service = user_service
        super().__init__(*args, **kwargs)

    @jwt_required(refresh=True)
    @auth_ns.response(200, "Токен обновлен", token_response_model)
    @auth_ns.response(401, "Требуется refresh токен")
    def post(self):
        result = self.user_service.refresh_user_tokens(get_current_user_id())
        return result, 200


@auth_ns.route("/change-password")
class ChangePasswordHandler(Resource):
    @inject
    def __init__(self, auth_service: UserService, *args, **kwargs):
        self.auth_service = auth_service
        super().__init__(*args, **kwargs)

    @jwt_required()
    @auth_ns.expect(change_password_model)
    @auth_ns.response(200, "Пароль изменен")
    @auth_ns.response(400, "Неверный текущий пароль")
    @auth_ns.response(401, "Требуется авторизация")
    def post(self):
        data = ChangePasswordBody.model_validate(request.get_json() or {})
        result = self.auth_service.change_password(
            user_id=get_current_user_id(),
            current_password=data.current_password,
            new_password=data.new_password,
        )
        return result, 200
