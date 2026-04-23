from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Any
from flask import Request

from app.core.error_handlers.service_error import ServiceError
from app.core.error_handlers.error_code import ErrorCode


class FileUploadDTO(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    file: Any
    is_main: bool = False
    folder: Optional[str] = None

    @classmethod
    def from_request(cls, req: Request):
        if 'file' not in req.files:
            raise ServiceError(
                code=ErrorCode.VALIDATION_ERROR,
                message="File is required"
            )

        is_main = req.form.get('is_main', 'false').lower() == 'true'

        return cls(
            file=req.files['file'],
            is_main=is_main,
            folder=req.form.get('folder')
        )