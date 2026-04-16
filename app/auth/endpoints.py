from flask import request
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restx import Resource
from injector import inject

from app.auth.model import RegisterBody
from app.auth.service import UserService
from app.auth.schemas import (
    register_model,
    login_model,
    token_response_model,
    user_model,
    auth_ns,
    change_password_model,
)
from app.tasks.mail_push_sms import EmailService


def get_current_user_id():
    return int(get_jwt_identity())


@auth_ns.route("/register")
@auth_ns.route("/login")
@auth_ns.route("/logout")
@auth_ns.route("/refresh")
@auth_ns.route("/change-password")
class AuthHandler(Resource):
    @inject
    def __init__(self, auth_service: UserService, user_service: UserService, *args, **kwargs):
        self._auth = auth_service
        self._user_service = user_service
        super().__init__(*args, **kwargs)

    def post(self):
        path = request.path

        if path.endswith('/register'):
            return self._register()
        elif path.endswith('/login'):
            return self._login()
        elif path.endswith('/logout'):
            return self._logout()
        elif path.endswith('/refresh'):
            return self._refresh()
        elif path.endswith('/change-password'):
            return self._change_password()
        else:
            return {"message": "Endpoint not found"}, 404

    @auth_ns.expect(register_model)
    @auth_ns.response(201, 'Пользователь создан', user_model)
    @auth_ns.response(400, 'Ошибка валидации')
    @auth_ns.response(409, 'Пользователь уже существует')
    def _register(self):
        body = RegisterBody.from_request(request)
        _, payload = self._auth.register(
            email=body.email,
            username=body.username,
            password=body.password,
            role_str=body.role,
        )
        EmailService.send_welcome_email(
            user_email=body.email,
            username=body.username
        )
        return {"message": "User created successfully", "user": payload}, 201

    @auth_ns.expect(login_model)
    @auth_ns.response(200, 'Успешный вход', token_response_model)
    @auth_ns.response(401, 'Неверные учетные данные')
    def _login(self):
        data = request.get_json() or {}
        result = self._auth.authenticate_user(
            login=data.get("login"),
            password=data.get("password"),
        )
        return result, 200

    @jwt_required()
    @auth_ns.response(200, 'Успешный выход')
    @auth_ns.response(401, 'Требуется авторизация')
    def _logout(self):
        self._auth.logout_user(get_current_user_id())
        return {"message": "Successfully logged out"}, 200

    @jwt_required(refresh=True)
    @auth_ns.response(200, 'Токен обновлен', token_response_model)
    @auth_ns.response(401, 'Требуется refresh токен')
    def _refresh(self):
        result = self._user_service.refresh_user_tokens(get_current_user_id())
        return result, 200

    @jwt_required()
    @auth_ns.expect(change_password_model)
    @auth_ns.response(200, 'Пароль изменен')
    @auth_ns.response(400, 'Неверный текущий пароль')
    @auth_ns.response(401, 'Требуется авторизация')
    def _change_password(self):
        data = request.get_json() or {}
        result = self._auth.change_password(
            user_id=get_current_user_id(),
            current_password=data.get('current_password'),
            new_password=data.get('new_password')
        )
        return result, 200