from flask_restx import Namespace, fields

uploads_ns = Namespace("uploads", description="Операции с файлами")


upload_response_model = uploads_ns.model(
    "UploadResponse",
    {
        "id": fields.Integer,
        "original_filename": fields.String,
        "url": fields.String,
        "size": fields.Integer,
        "content_type": fields.String,
        "created_at": fields.String,
    },
)

success_response_model = uploads_ns.model(
    "SuccessResponse",
    {
        "message": fields.String(description="Сообщение об успехе"),
        "photo_id": fields.Integer,
        "is_main": fields.Boolean,
    },
)

photo_response_model = uploads_ns.model(
    "PhotoResponse",
    {
        "id": fields.Integer,
        "url": fields.String,
        "thumbnail_url": fields.String,
        "is_main": fields.Boolean,
        "created_at": fields.String,
    },
)

photos_list_model = uploads_ns.model(
    "PhotosList",
    {
        "items": fields.List(fields.Nested(photo_response_model)),
        "total": fields.Integer,
    },
)
