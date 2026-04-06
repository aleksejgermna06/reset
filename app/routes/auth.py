from flask import request
from flask_restx import Resource
from flask_jwt_extended import (
    jwt_required,
    get_jwt_identity
)
from app.routes.auth_ns import (
    auth_ns,
    login_model,
    profile_update_model,
    register_model,
    token_response_model,
    user_model,
)
from app.schemas.auth import RegisterBody
from app.schemas.validation import format_validation_error
from app.services.user_service import UserService
from pydantic import ValidationError
from app import db
from app.models.enums import UserRole
from app.models.user import User

@auth_ns.route('/register')
class Register(Resource):
    @auth_ns.expect(register_model)
    @auth_ns.response(201, 'Пользователь создан', user_model)
    @auth_ns.response(409, 'Пользователь уже существует')
    def post(self):
        try:
            body = RegisterBody.model_validate(request.get_json() or {})
        except ValidationError as e:
            return {"error": format_validation_error(e)}, 400

        service = UserService()
        try:
            _user, payload = service.register(
                email=body.email,
                username=body.username,
                password=body.password,
                role=body.role,
            )
        except ValueError as e:
            msg = str(e)
            if msg == "EMAIL_EXISTS":
                return {"error": "Email already exists"}, 409
            if msg == "USERNAME_EXISTS":
                return {"error": "Username already exists"}, 409
            return {"error": msg}, 400

        return {
            "message": "User created successfully",
            "user": payload,
        }, 201


@auth_ns.route('/login')
class Login(Resource):
    @auth_ns.expect(login_model)
    @auth_ns.response(200, 'Успешный вход', token_response_model)
    def post(self):
        data = request.get_json() or {}
        service = UserService()

        try:
            result = service.authenticate_user(
                login=data.get('login'),
                password=data.get('password')
            )
            return result, 200
        except ValueError as e:
            error_msg = str(e)
            if error_msg == "INVALID_CREDENTIALS":
                return {'error': 'Invalid login or password'}, 401
            return {'error': 'Login and password are required'}, 400

@auth_ns.route('/logout')
class Logout(Resource):
    @jwt_required()
    @auth_ns.response(200, 'Успешный выход')
    def post(self):
        user_id = int(get_jwt_identity())
        UserService().logout_user(user_id)
        return {'message': 'Successfully logged out'}, 200


@auth_ns.route('/me')
class CurrentUser(Resource):
    @jwt_required()
    @auth_ns.response(200, 'Информация о пользователе')
    def get(self):
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)

        if not user:
            return {'error': 'User not found'}, 404

        response_data = user.to_full_profile_dict()

        if user.role == UserRole.EXPERT:
            response_data['expert_stats'] = UserService.get_expert_stats(user)

        return response_data, 200


@auth_ns.route('/profile')
class UpdateProfile(Resource):
    @jwt_required()
    @auth_ns.expect(profile_update_model)
    @auth_ns.response(200, 'Профиль обновлен')
    def put(self):
        user_id = int(get_jwt_identity())
        try:
            profile = UserService().update_user_profile(user_id, request.get_json())
            return {
                'full_name': profile.full_name,
                'phone': profile.phone,
                'avatar': profile.avatar,
                'bio': profile.bio
            }, 200
        except ValueError as e:
            return {'error': str(e)}, 404