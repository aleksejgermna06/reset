from flask import request
from flask_restx import Namespace, Resource, fields
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity,
    decode_token
)
from datetime import datetime, timedelta
from app import db
from app.models.user import User, Profile

from app.routes.auth_ns import (
    auth_ns,
    login_model,
    profile_update_model,
    register_model,
    token_response_model,
    user_model,
)
from app.schemas.auth import LoginBody, ProfileUpdateBody, RegisterBody
from app.schemas.validation import format_validation_error
from app.services.user_service import UserService
from pydantic import ValidationError
from app import db
from app.models.enums import UserRole
from app.models.user import User
from app.repositories.user_repository import UserRepository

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
    @auth_ns.response(401, 'Неверные учетные данные')
    def post(self):
        data = request.get_json()

        if not data.get('login') or not data.get('password'):
            return {'error': 'Login and password are required'}, 400

        user = User.query.filter(
            (User.email == data['login']) | (User.username == data['login'])
        ).first()

        if not user or not user.check_password(data['password']):
            return {'error': 'Invalid credentials'}, 401

        additional_claims = {
            'role': user.role,
            'user_id': user.id
        }

        access_token = create_access_token(
            identity=str(user.id),
            additional_claims=additional_claims,
            expires_delta=timedelta(minutes=15)
        )

        refresh_token = create_refresh_token(
            identity=str(user.id),
            expires_delta=timedelta(days=30)
        )

        user.set_refresh_token(refresh_token)
        db.session.commit()

        return {
            'access_token': access_token,
            'refresh_token': refresh_token,
            'token_type': 'Bearer',
            'access_expires_in': 900,
            'refresh_expires_in': 2592000,
            'user': {
                'id': user.id,
                'email': user.email,
                'username': user.username,
                'role': user.role,
                'is_verified': user.is_verified
            }
        }, 200


@auth_ns.route('/logout')
class Logout(Resource):
    @jwt_required()
    @auth_ns.response(200, 'Успешный выход')
    def post(self):
        user_id = get_jwt_identity()
        user = User.query.get(int(user_id))

        if user:
            user.clear_refresh_token()
            db.session.commit()

        return {'message': 'Successfully logged out'}, 200


@auth_ns.route('/me')
class CurrentUser(Resource):
    @jwt_required()
    @auth_ns.response(200, 'Информация о пользователе')
    def get(self):
        user_id = get_jwt_identity()
        user = User.query.get(int(user_id))

        if not user:
            return {'error': 'User not found'}, 404

        return {
            'id': user.id,
            'email': user.email,
            'username': user.username,
            'role': user.role,
            'is_verified': user.is_verified,
            'created_at': user.created_at.isoformat(),
            'profile': {
                'full_name': user.profile.full_name if user.profile else None,
                'phone': user.profile.phone if user.profile else None,
                'avatar': user.profile.avatar if user.profile else None,
                'bio': user.profile.bio if user.profile else None
            }
        }, 200


@auth_ns.route('/profile')
class UpdateProfile(Resource):
    @jwt_required()
    @auth_ns.expect(profile_update_model)
    @auth_ns.response(200, 'Профиль обновлен')
    def put(self):
        user_id = get_jwt_identity()
        user = User.query.get(int(user_id))

        if not user:
            return {'error': 'User not found'}, 404

        data = request.get_json()

        if user.profile:
            if 'full_name' in data:
                user.profile.full_name = data['full_name']
            if 'phone' in data:
                user.profile.phone = data['phone']
            if 'avatar' in data:
                user.profile.avatar = data['avatar']
            if 'bio' in data:
                user.profile.bio = data['bio']

            db.session.commit()

        return {
            'full_name': user.profile.full_name,
            'phone': user.profile.phone,
            'avatar': user.profile.avatar,
            'bio': user.profile.bio
        }, 200