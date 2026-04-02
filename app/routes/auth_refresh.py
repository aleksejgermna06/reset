from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from app.routes.auth_ns import auth_ns
from flask import current_app
from flask_restx import Resource
from flask_jwt_extended import (
    jwt_required,
    get_jwt_identity,
    create_access_token,
    create_refresh_token
)
from app.repositories.user_repository import UserRepository


@auth_ns.route("/refresh")
class RefreshToken(Resource):
    @auth_ns.doc(security='Bearer Auth')
    @jwt_required(refresh=True)
    def post(self):
        user_id = get_jwt_identity()

        users = UserRepository()
        user = users.find_by_id(int(user_id))

        if not user:
            return {"error": "User not found"}, 401

        expires_delta = current_app.config.get("JWT_ACCESS_TOKEN_EXPIRES")
        expires_in = int(expires_delta.total_seconds()) if hasattr(expires_delta, 'total_seconds') else 900

        new_access_token = create_access_token(
            identity=str(user.id),
            additional_claims={
                "role": user.role.value if hasattr(user.role, 'value') else user.role,
                "user_id": user.id
            },
            expires_delta=expires_delta
        )

        new_refresh_token = create_refresh_token(identity=str(user.id))

        user.refresh_token = new_refresh_token

        try:
            users.commit()
        except IntegrityError as e:
            users.rollback()
            current_app.logger.error(f"Integrity error during refresh: {str(e)}")
            return {"error": "Data integrity violation"}, 400
        except SQLAlchemyError as e:
            users.rollback()
            current_app.logger.error(f"Database error during refresh: {str(e)}")
            return {"error": "Database service unavailable"}, 500

        return {
            "access_token": new_access_token,
            "refresh_token": new_refresh_token,
            "token_type": "Bearer",
            "expires_in": expires_in,
        }, 200
