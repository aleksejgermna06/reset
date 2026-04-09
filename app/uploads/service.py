from app.core.error_handlers.error_code import ErrorCode
from app.core.error_handlers.service_error import ServiceError
from app.utils.s3_storage import ensure_bucket_exists, generate_presigned_put


class UploadService:
    def create_presigned_upload(self, user_id: int, filename: str, content_type: str | None = None) -> dict:
        if not filename:
            raise ServiceError(code=ErrorCode.FILENAME_REQUIRED)
        ensure_bucket_exists()
        return generate_presigned_put(filename=filename, user_id=user_id, content_type=content_type)

