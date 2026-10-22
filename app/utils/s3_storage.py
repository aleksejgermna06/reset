import os
import uuid
from typing import Optional, Tuple
from urllib.parse import urlparse

import boto3
from botocore.config import Config as BotoConfig
from botocore.exceptions import ClientError
from flask import current_app


def _to_bool(value: str) -> bool:
    return str(value).lower() in {"1", "true", "yes", "on"}


def s3_settings() -> dict:
    endpoint = os.getenv("S3_ENDPOINT_URL", "http://minio:9000")
    return {
        "endpoint_url": endpoint,
        "public_endpoint": os.getenv("S3_PUBLIC_ENDPOINT", endpoint),
        "access_key": os.getenv("S3_ACCESS_KEY", "minioadmin"),
        "secret_key": os.getenv("S3_SECRET_KEY", "minioadmin"),
        "bucket": os.getenv("S3_BUCKET", "plant-uploads"),
        "region": os.getenv("S3_REGION", "us-east-1"),
        "use_ssl": _to_bool(os.getenv("S3_USE_SSL", "false")),
        "expires": int(os.getenv("S3_PRESIGNED_EXPIRES", "900")),
    }


def s3_client():
    cfg = s3_settings()
    return boto3.client(
        "s3",
        endpoint_url=cfg["endpoint_url"],
        aws_access_key_id=cfg["access_key"],
        aws_secret_access_key=cfg["secret_key"],
        region_name=cfg["region"],
        use_ssl=cfg["use_ssl"],
        config=BotoConfig(signature_version="s3v4"),
    )


def ensure_bucket_exists() -> None:
    cfg = s3_settings()
    client = s3_client()
    try:
        client.head_bucket(Bucket=cfg["bucket"])
    except ClientError:
        client.create_bucket(Bucket=cfg["bucket"])


def build_object_key(user_id: int, filename: str, prefix: str = "raw/requests") -> str:
    safe_name = os.path.basename(filename or "photo.jpg")
    return f"{prefix}/{user_id}/{uuid.uuid4().hex}_{safe_name}"


def parse_s3_url(value: str) -> Tuple[Optional[str], Optional[str]]:
    if not value:
        return None, None
    if value.startswith("s3://"):
        parsed = urlparse(value)
        return parsed.netloc, parsed.path.lstrip("/")
    if value.startswith("http://") or value.startswith("https://"):
        parsed = urlparse(value)
        path = parsed.path.lstrip("/")
        if "/" not in path:
            return None, None
        bucket, key = path.split("/", 1)
        return bucket, key
    return None, None


def build_public_url(bucket: str, key: str) -> str:
    public_endpoint = s3_settings()["public_endpoint"].rstrip("/")
    if public_endpoint.startswith("http://") and not public_endpoint.startswith(
        "http://localhost"
    ):
        public_endpoint = public_endpoint.replace("http://", "https://")
    return f"{public_endpoint}/{bucket}/{key}"


def upload_fileobj_to_s3(
    file_obj, user_id: int, filename: str, prefix: str = "raw/requests"
) -> str:
    cfg = s3_settings()
    client = s3_client()

    object_key = build_object_key(user_id=user_id, filename=filename, prefix=prefix)

    content_type = getattr(file_obj, "content_type", None) or "image/jpeg"
    if content_type == "application/octet-stream":
        content_type = "image/jpeg"

    try:
        client.upload_fileobj(
            file_obj, cfg["bucket"], object_key, ExtraArgs={"ContentType": content_type}
        )
    except ClientError as e:
        current_app.logger.error(f"MinIO upload error: {e}")
        raise RuntimeError(f"Could not upload file to S3: {e}")

    return f"s3://{cfg['bucket']}/{object_key}"


def build_public_url_from_s3_url(s3_url: str) -> str:
    bucket, key = parse_s3_url(s3_url)
    if bucket and key:
        public_url = build_public_url(bucket, key)
        if public_url.startswith(("http://", "https://")):
            return public_url
    return "/test_data/img_1.png"


def delete_file_from_s3(key: str) -> bool:
    cfg = s3_settings()
    client = s3_client()

    try:
        client.delete_object(Bucket=cfg["bucket"], Key=key)
        return True
    except ClientError as e:
        raise Exception(f"Ошибка удаления из S3: {e}")


def generate_presigned_get(object_key: str, expires_in: int = 3600) -> str:
    """Генерирует presigned URL для просмотра файла"""
    cfg = s3_settings()
    client = s3_client()

    try:
        url = client.generate_presigned_url(
            "get_object",
            Params={"Bucket": cfg["bucket"], "Key": object_key},
            ExpiresIn=expires_in,
        )
        return url
    except ClientError as e:
        current_app.logger.error(f"Failed to generate presigned URL: {e}")
        return ""
