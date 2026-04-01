from flask import current_app, request as flask_request, send_from_directory
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restx import Namespace, Resource
from flask_restx import fields

from app.utils.s3_storage import ensure_bucket_exists, generate_presigned_put

uploads_ns = Namespace("uploads", description="Presigned загрузка и раздача файлов")

presign_upload_body = uploads_ns.model(
    "PresignUploadRequest",
    {
        "filename": fields.String(required=True, description="Имя файла, например leaf.jpg"),
        "content_type": fields.String(required=False, description="MIME-тип, например image/jpeg"),
    },
)


@uploads_ns.route("/presign")
class UploadPresign(Resource):
    @jwt_required()
    @uploads_ns.expect(presign_upload_body, validate=True)
    def post(self):
        data = flask_request.get_json() or {}
        filename = data.get("filename")
        if not filename:
            return {"error": "filename is required"}, 400

        user_id = int(get_jwt_identity())
        content_type = data.get("content_type")
        ensure_bucket_exists()
        payload = generate_presigned_put(filename=filename, user_id=user_id, content_type=content_type)
        return payload, 200


@uploads_ns.route("/<path:filename>")
class Uploads(Resource):
    def get(self, filename: str):
        upload_dir = current_app.config.get("UPLOAD_DIR")
        return send_from_directory(upload_dir, filename)

