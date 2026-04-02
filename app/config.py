import os
from datetime import timedelta

from dotenv import load_dotenv

load_dotenv()


def _bool_env(name: str, default: bool = False) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "on")


def _timedelta_seconds(env_name: str, default_seconds: int) -> timedelta:
    raw = os.getenv(env_name)
    if raw is None:
        return timedelta(seconds=default_seconds)
    return timedelta(seconds=int(raw))


class Config:

    SECRET_KEY = os.getenv("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    DEBUG = _bool_env("DEBUG", default=False)
    TESTING = _bool_env("TESTING", default=False)

    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    JWT_ACCESS_TOKEN_EXPIRES = _timedelta_seconds("JWT_ACCESS_TOKEN_EXPIRES", 900)
    JWT_REFRESH_TOKEN_EXPIRES = _timedelta_seconds("JWT_REFRESH_TOKEN_EXPIRES", 1296000)

    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB

    UPLOAD_DIR = os.getenv("UPLOAD_DIR", os.path.join(os.getcwd(), "uploads"))

    S3_ENDPOINT_URL = os.getenv("S3_ENDPOINT_URL", "http://minio:9000")
    S3_PUBLIC_ENDPOINT = os.getenv("S3_PUBLIC_ENDPOINT", "http://localhost:9000")
    S3_ACCESS_KEY = os.getenv("S3_ACCESS_KEY", "minioadmin")
    S3_SECRET_KEY = os.getenv("S3_SECRET_KEY", "minioadmin")
    S3_BUCKET = os.getenv("S3_BUCKET", "plant-uploads")
    S3_REGION = os.getenv("S3_REGION", "us-east-1")
    S3_USE_SSL = os.getenv("S3_USE_SSL", "false").lower() == "true"
    S3_PRESIGNED_EXPIRES = int(os.getenv("S3_PRESIGNED_EXPIRES", "900"))
    ENABLE_NSFW_CHECK = os.getenv("ENABLE_NSFW_CHECK", "false").lower() == "true"
