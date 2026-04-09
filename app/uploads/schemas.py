from flask_restx import Namespace, fields

uploads_ns = Namespace("uploads", description="загрузка и раздача файлов")

presign_upload_body = uploads_ns.model(
    "PresignUploadRequest",
    {
        "filename": fields.String(required=True, description="Имя файла, например leaf.jpg"),
        "content_type": fields.String(required=False, description="MIME-тип, например image/jpeg"),
    },
)