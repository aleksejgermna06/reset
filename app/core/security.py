import os
from datetime import timedelta

from flask_jwt_extended import create_access_token, create_refresh_token


def generate_user_tokens(user):
    additional_claims = {
        "role": user.role,
        "user_id": user.id,
    }

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims=additional_claims,
        expires_delta=timedelta(minutes=15),
    )

    refresh_token = create_refresh_token(
        identity=str(user.id),
        expires_delta=timedelta(days=30),
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "Bearer",
        "access_expires_in": int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", "900")),
        "refresh_expires_in": int(os.getenv("JWT_REFRESH_TOKEN_EXPIRES", "1296000")),
    }
