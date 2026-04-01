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

auth_ns = Namespace('auth', description='Аутентификация и управление пользователями')

register_model = auth_ns.model('Register', {
    'email': fields.String(required=True, description='Email пользователя'),
    'username': fields.String(required=True, description='Имя пользователя'),
    'password': fields.String(required=True, description='Пароль'),
    'role': fields.String(description='Роль', enum=['client', 'expert', 'admin'], default='client')
})

login_model = auth_ns.model('Login', {
    'login': fields.String(required=True, description='Email или имя пользователя'),
    'password': fields.String(required=True, description='Пароль')
})

refresh_model = auth_ns.model('Refresh', {
    'refresh_token': fields.String(required=True, description='Refresh токен')
})

profile_update_model = auth_ns.model('ProfileUpdate', {
    'full_name': fields.String(description='Полное имя'),
    'phone': fields.String(description='Телефон'),
    'avatar': fields.String(description='URL аватара'),
    'bio': fields.String(description='О себе')
})

user_model = auth_ns.model('User', {
    'id': fields.Integer,
    'email': fields.String,
    'username': fields.String,
    'role': fields.String,
    'is_verified': fields.Boolean,
    'created_at': fields.String
})

token_response_model = auth_ns.model('TokenResponse', {
    'access_token': fields.String,
    'refresh_token': fields.String,
    'token_type': fields.String,
    'access_expires_in': fields.Integer,
    'refresh_expires_in': fields.Integer,
    'user': fields.Nested(user_model)
})


@auth_ns.route('/register')
class Register(Resource):
    @auth_ns.expect(register_model)
    @auth_ns.response(201, 'Пользователь создан', user_model)
    @auth_ns.response(409, 'Пользователь уже существует')
    def post(self):
        data = request.get_json()

        if not data.get('email') or not data.get('username') or not data.get('password'):
            return {'error': 'Email, username and password are required'}, 400

        if User.query.filter_by(email=data['email']).first():
            return {'error': 'Email already exists'}, 409

        if User.query.filter_by(username=data['username']).first():
            return {'error': 'Username already exists'}, 409

        try:
            user = User(
                email=data['email'],
                username=data['username'],
                role=data.get('role', 'client')
            )
            user.set_password(data['password'])

            db.session.add(user)
            db.session.commit()
        except ValueError as e:
            db.session.rollback()
            return {'error': str(e)}, 400

        profile = Profile(user_id=user.id)
        db.session.add(profile)
        db.session.commit()

        return {
            'message': 'User created successfully',
            'user': {
                'id': user.id,
                'email': user.email,
                'username': user.username,
                'role': user.role,
                'is_verified': user.is_verified,
                'created_at': user.created_at.isoformat()
            }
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


@auth_ns.route('/refresh')
class RefreshToken(Resource):
    @auth_ns.expect(refresh_model)
    @auth_ns.response(200, 'Токен обновлен')
    def post(self):
        data = request.get_json()
        refresh_token = data.get('refresh_token')

        if not refresh_token:
            return {'error': 'Refresh token required'}, 400

        user = User.query.filter_by(refresh_token=refresh_token).first()

        if not user:
            return {'error': 'Invalid refresh token'}, 401

        try:
            decoded = decode_token(refresh_token, allow_expired=True)
            exp_timestamp = decoded.get('exp')

            if exp_timestamp and datetime.now().timestamp() >  exp_timestamp: #if exp_timestamp and datetime.utcnow().timestamp() > exp_timestamp:
                user.clear_refresh_token()
                db.session.commit()
                return {'error': 'Refresh token expired'}, 401

        except Exception:
            user.clear_refresh_token()
            db.session.commit()
            return {'error': 'Invalid refresh token'}, 401

        additional_claims = {
            'role': user.role,
            'user_id': user.id
        }

        new_access_token = create_access_token(
            identity=str(user.id),
            additional_claims=additional_claims,
            expires_delta=timedelta(minutes=15)
        )

        return {
            'access_token': new_access_token,
            'token_type': 'Bearer',
            'expires_in': 900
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