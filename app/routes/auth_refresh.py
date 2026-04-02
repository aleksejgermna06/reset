from datetime import datetime, timedelta

from flask import request
from flask_jwt_extended import create_access_token, decode_token
from flask_restx import Resource

from app import db
from app.repositories.user_repository import UserRepository
from app.models.enums import UserRole
from app.routes.auth_ns import auth_ns, refresh_model
from app.schemas.auth import RefreshBody
from app.schemas.validation import format_validation_error
from pydantic import ValidationError


@auth_ns.route("/refresh")
class RefreshToken(Resource):
    @auth_ns.expect(refresh_model)
    @auth_ns.response(200, "Токен обновлен")
    def post(self):
        try:
            body = RefreshBody.model_validate(request.get_json() or {})
        except ValidationError as e:
            return {"error": format_validation_error(e)}, 400

        users = UserRepository()
        user = users.find_by_refresh_token(body.refresh_token)

        if not user:
            return {"error": "Invalid refresh token"}, 401

        try:
            decoded = decode_token(body.refresh_token, allow_expired=True)
            exp_timestamp = decoded.get("exp")

            if exp_timestamp and datetime.now().timestamp() > exp_timestamp:
                user.clear_refresh_token()
                db.session.commit()
                return {"error": "Refresh token expired"}, 401

        except Exception:
            user.clear_refresh_token()
            db.session.commit()
            return {"error": "Invalid refresh token"}, 401

        role_val = user.role.value if isinstance(user.role, UserRole) else user.role
        additional_claims = {
            "role": role_val,
            "user_id": user.id,
        }

        new_access_token = create_access_token(
            identity=str(user.id),
            additional_claims=additional_claims,
            expires_delta=timedelta(minutes=15),
        )

        return {
            "access_token": new_access_token,
            "token_type": "Bearer",
            "expires_in": 900,
        }, 200
