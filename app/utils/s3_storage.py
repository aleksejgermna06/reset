import os
import uuid
from typing import Optional, Tuple
from urllib.parse import urlparse
from flask import current_app

import boto3
from botocore.config import Config as BotoConfig
from botocore.exceptions import ClientError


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


def generate_presigned_put(filename: str, user_id: int, content_type: Optional[str] = None) -> dict:
    cfg = s3_settings()
    client = s3_client()
    object_key = build_object_key(user_id=user_id, filename=filename)
    params = {"Bucket": cfg["bucket"], "Key": object_key}
    if content_type:
        params["ContentType"] = content_type
    upload_url = client.generate_presigned_url(
        "put_object",
        Params=params,
        ExpiresIn=cfg["expires"],
        HttpMethod="PUT",
    )
    return {
        "upload_url": upload_url,
        "object_key": object_key,
        "s3_url": f"s3://{cfg['bucket']}/{object_key}",
        "public_url": build_public_url(cfg["bucket"], object_key),
        "expires_in": cfg["expires"],
    }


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
    return f"{public_endpoint}/{bucket}/{key}"


def upload_fileobj_to_s3(file_obj, user_id: int, filename: str) -> str:

    cfg = s3_settings()
    client = s3_client()

    object_key = build_object_key(user_id=user_id, filename=filename)

    try:
        client.upload_fileobj(
            file_obj,
            cfg["bucket"],
            object_key,
            ExtraArgs={
                "ContentType": file_obj.content_type
            }
        )
    except ClientError as e:
        current_app.logger.error(f"MinIO upload error: {e}")
        raise RuntimeError(f"Could not upload file to S3: {e}")

    return f"s3://{cfg['bucket']}/{object_key}"

